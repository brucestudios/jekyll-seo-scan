# Jekyll SEO Scanner

A Python tool to scan Jekyll-generated websites for common SEO issues. Helps identify and fix problems that could affect search engine rankings and user experience.

## Features

- ✅ Checks for missing or empty title tags
- ✅ Checks for missing or empty meta descriptions
- ✅ Validates title tag length (recommended < 60 characters)
- ✅ Validates meta description length (recommended < 160 characters)
- ✅ Checks for missing H1 tags
- ✅ Detects multiple H1 tags (should have only one)
- ✅ Validates heading hierarchy (H1 → H2 → H3, etc.)
- ✅ Checks images for missing alt attributes
- ✅ Supports scanning local Jekyll `_site` directory
- ✅ Supports scanning live websites via URL crawling
- ✅ Provides severity levels (High, Medium, Low) for issues
- ✅ Actionable fix suggestions

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/jekyll-seo-scan.git
cd jekyll-seo-scan

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Scan Local Jekyll Site

```bash
python seo_scan.py --site /path/to/your/jekyll/site/_site
```

### Scan Live Website

```bash
python seo_scan.py --url https://example.com --max-pages 20
```

### Verbose Output

```bash
python seo_scan.py --site ./_site -v
```

## Requirements

- Python 3.6+
- beautifulsoup4
- requests
- lxml (for faster parsing)

Install with:
```bash
pip install beautifulsoup4 requests lxml
```

Or use the provided requirements.txt:
```bash
pip install -r requirements.txt
```

## Output

The scanner categorizes issues by severity:

- 🔴 **High**: Critical SEO issues that should be fixed immediately (missing titles, missing meta descriptions, missing H1)
- 🟡 **Medium**: Important issues that affect SEO performance (title/description too long, multiple H1, missing alt text)
- 🟢 **Low**: Minor issues that are good practice to fix (heading hierarchy)

Each issue includes:
- Type of issue
- Descriptive message
- Severity level
- Location (file path or URL scanned)

## Example Output

```
📊 SEO Scan Results: 2 high, 3 medium, 1 low severity issues

🔴 HIGH SEVERITY:
  - [./_site/about.html] Missing or empty title tag
  - [./_site/index.html] Missing or empty meta description

🟡 MEDIUM SEVERITY:
  - [./_site/posts/2026-01-01-welcome.md] Title tag is too long (65 characters, max 60 recommended)
  - [./_site/index.html] Multiple H1 tags found (2), recommended to have only one
  - [./_site/assets/logo.png] Image missing alt attribute: assets/logo.png

🟢 LOW SEVERITY:
  - [./_site/posts/2026-01-01-welcome.md] Heading hierarchy issue: h3 found after h1

💡 Quick Fix Suggestions:
  - Add <title> tags to your HTML pages
  - Add meta description tags: <meta name="description" content="...">
  - Ensure each page has exactly one H1 tag
  - Add alt attributes to all <img> tags
```

## License

MIT License - feel free to use and modify as needed.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request