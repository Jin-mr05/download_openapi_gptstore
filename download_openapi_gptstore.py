#!/usr/bin/env python3
"""
download_openapi_gptstore.py

Yêu cầu:
    pip install playwright
    playwright install

Chạy:
    python download_openapi_gptstore.py
"""

import os
import json
import logging
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

# Config
URL = "https://gptstore.ai/gpts/actions"
OUTPUT_DIR = Path(__file__).resolve().parent / "har"
WAIT_TIMEOUT = 30000  # ms

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def safe_filename(s: str) -> str:
    keep = "-_.() abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    return "".join(c if c in keep else "_" for c in s).strip()[:120]


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    logging.info(f"Output folder: {OUTPUT_DIR}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        logging.info(f"Opening {URL} ...")
        page.goto(URL, wait_until="networkidle", timeout=WAIT_TIMEOUT)

        # Find all "View Action Spec" links which lead to individual action pages
        spec_links = page.eval_on_selector_all(
            'a:has-text("View Action Spec")',
            """els => els.map(e => {
                // try to find a human-friendly title near the anchor (closest parent row/card)
                const row = e.closest('tr, article, .card, .gpt-card') || e.parentElement;
                let title = null;
                let gpt_name = null;
                if (row) {
                    // Look for GPT name in the row - usually the first link or heading
                    const nameLink = row.querySelector('a:not([href*="/actions"])');
                    if (nameLink) gpt_name = nameLink.innerText.trim();
                    
                    // Also try common title patterns
                    const t = row.querySelector('h1, h2, h3, .title, .name, .gpt-title');
                    if (t) title = t.innerText.trim();
                }
                return { 
                    href: e.href, 
                    label: e.innerText.trim(), 
                    title: title || gpt_name || null,
                    gpt_name: gpt_name || null
                };
            })""",
        )

        logging.info(f"Found {len(spec_links)} 'View Action Spec' links.")

        # Now we need to visit each action spec page to get the actual download links
        saved = 0
        skipped = 0
        errors = 0

        for i, spec_link in enumerate(spec_links):
            action_url = spec_link.get("href")
            if not action_url:
                continue

            # Make sure it's a full URL
            if action_url.startswith("/"):
                action_url = "https://gptstore.ai" + action_url

            logging.info(f"[{i+1}/{len(spec_links)}] Processing: {action_url}")

            try:
                # Navigate to the action spec page
                page.goto(action_url, wait_until="networkidle", timeout=WAIT_TIMEOUT)
                page.wait_for_timeout(2000)  # Wait for any dynamic content

                # Look for download links on this page and process them immediately
                download_links = page.eval_on_selector_all(
                    'a[download="openapi.json"]',
                    """els => els.map(e => ({
                        href: e.href,
                        label: e.innerText.trim(),
                        download: e.getAttribute('download')
                    }))""",
                )

                for dl_idx, dl in enumerate(download_links):
                    href = dl.get("href")
                    label = dl.get("label", "")
                    title = spec_link.get("gpt_name") or spec_link.get("title") or ""

                    logging.info(f"  Processing download link [{dl_idx+1}]: {href}")

                    try:
                        # Fetch the blob URL content immediately while on the same page
                        content_text = None
                        if href:
                            try:
                                content_text = page.evaluate(
                                    """async (blobUrl) => {
                                        const res = await fetch(blobUrl);
                                        const txt = await res.text();
                                        return txt;
                                    }""",
                                    href,
                                )
                            except PlaywrightTimeoutError:
                                logging.warning(
                                    f"    Timeout when fetching blob url: {href}"
                                )
                                content_text = None
                        else:
                            logging.warning("    No href found, skipping.")
                            content_text = None

                        if not content_text:
                            logging.warning(
                                "    No content returned for this href, skipping."
                            )
                            errors += 1
                            continue

                        # Parse JSON
                        try:
                            data = json.loads(content_text)
                        except Exception as ex:
                            logging.warning(f"    Cannot parse JSON: {ex}")
                            errors += 1
                            continue

                        # Check securitySchemes rule
                        sec = (
                            data.get("components", {}).get("securitySchemes", {})
                            or data.get("securitySchemes", {})
                            or {}
                        )
                        has_httpbearer = False
                        # Normalize keys
                        for k, v in sec.items():
                            if not isinstance(v, dict):
                                continue
                            # check name and fields
                            typ = v.get("type", "")
                            scheme = v.get("scheme", "")
                            # also accept different capitalizations
                            if (k.lower() == "httpbearer") or (
                                typ == "http" and scheme == "bearer"
                            ):
                                has_httpbearer = True
                                break

                        if has_httpbearer:
                            logging.info(
                                "    Skipped (contains HTTPBearer bearer securityScheme)."
                            )
                            skipped += 1
                            continue

                        # Determine filename
                        base_name = title or label or f"openapi_{i}_{dl_idx}"
                        filename = safe_filename(base_name)
                        # ensure unique
                        out_path = OUTPUT_DIR / f"{filename}.json"
                        counter = 1
                        while out_path.exists():
                            out_path = OUTPUT_DIR / f"{filename}_{counter}.json"
                            counter += 1

                        # Save file
                        with open(out_path, "w", encoding="utf-8") as f:
                            json.dump(data, f, indent=2, ensure_ascii=False)
                        saved += 1
                        logging.info(f"    Saved to {out_path}")

                    except Exception as e:
                        logging.error(f"    Error processing download link: {e}")
                        errors += 1
                        continue

            except Exception as e:
                logging.warning(f"Error visiting action page {action_url}: {e}")
                errors += 1
                continue

        context.close()
        browser.close()


if __name__ == "__main__":
    main()
