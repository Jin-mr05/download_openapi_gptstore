# GPT Store OpenAPI Schema Collector

A Python tool to automatically download OpenAPI schemas from GPT Store action specifications. This tool scrapes GPT Store's action directory and collects API specifications for analysis and research purposes.

## 🎯 Purpose

This project helps developers and researchers:
- Collect OpenAPI schemas from various GPT Store actions
- Analyze API patterns and structures used by GPT plugins
- Research authentication methods and API designs
- Build datasets for API analysis and machine learning

## 🚀 Features

- **Automated Scraping**: Uses Playwright to navigate GPT Store and extract OpenAPI specs
- **Smart Filtering**: Automatically skips APIs with HTTPBearer authentication to focus on publicly accessible schemas
- **Safe File Naming**: Converts GPT names to safe filenames for cross-platform compatibility
- **Duplicate Handling**: Automatically handles filename conflicts with incremental numbering
- **Error Handling**: Robust error handling with detailed logging for debugging
- **JSON Validation**: Validates downloaded content as proper JSON before saving

## 📋 Requirements

- Python 3.7+
- Playwright

## 🛠️ Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd get-schema-agents
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install playwright
playwright install
```

## 🔧 Usage

Run the script to start collecting OpenAPI schemas:

```bash
python download_openapi_gptstore.py
```

The script will:
1. Navigate to the GPT Store actions directory
2. Find all "View Action Spec" links
3. Visit each action page
4. Download available OpenAPI specifications
5. Save them to the `har/` directory with descriptive filenames

## 📁 Output Structure

Downloaded schemas are saved in the `har/` directory with filenames based on the GPT names:

```
har/
├── Scholar_GPT.json
├── Canva.json
├── Video_GPT_by_VEED.json
├── AI_Humanizer.json
└── ...
```

Each file contains a complete OpenAPI 3.x specification in JSON format.

## ⚙️ Configuration

You can modify these constants in the script:

- `URL`: Target GPT Store URL (default: "https://gptstore.ai/gpts/actions")
- `OUTPUT_DIR`: Output directory for downloaded schemas (default: "./har")
- `WAIT_TIMEOUT`: Timeout for page operations in milliseconds (default: 30000)

## 🔍 Filtering Logic

The tool automatically filters out APIs that contain HTTPBearer authentication schemes, focusing on publicly accessible APIs. This helps ensure the collected schemas represent APIs that can be used without complex authentication setup.

## 📊 Logging

The script provides detailed logging including:
- Number of action spec links found
- Processing status for each GPT
- Download success/failure notifications
- Filtering decisions (skipped vs saved)
- Final statistics (saved, skipped, errors)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## ⚠️ Legal Notice

This tool is designed for research and educational purposes. Please ensure you comply with:
- GPT Store's Terms of Service
- Robots.txt and rate limiting guidelines
- Applicable copyright and intellectual property laws
- API providers' terms of service

Always respect the websites and services you're accessing.

## 📝 License

This project is available under the MIT License. See the LICENSE file for more details.

## 🐛 Troubleshooting

**Common Issues:**

1. **Timeout Errors**: Increase `WAIT_TIMEOUT` if you're experiencing timeouts
2. **Permission Errors**: Ensure you have write permissions to the output directory
3. **Playwright Issues**: Run `playwright install` to ensure browsers are properly installed
4. **Network Issues**: Check your internet connection and proxy settings

**Debug Mode:**

To enable more detailed logging, modify the logging level:
```python
logging.basicConfig(level=logging.DEBUG, format="%(levelname)s: %(message)s")
```

## 📈 Statistics

The current collection includes schemas from various GPT actions including:
- Research tools (Scholar GPT, SciSpace)
- Design tools (Canva, Presentation generators)
- Document processors (PDF tools)
- AI utilities (Humanizers, music generators)
- And many more...

Check the `har/` directory for the complete collection of downloaded schemas.