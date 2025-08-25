# OLX Car Cover Scraper 🚗🛡️

A robust web scraper to fetch car cover listings from OLX India. This project includes both BeautifulSoup and Selenium-based scrapers with multiple fallback strategies to handle different website structures and anti-bot measures.

## Features ✨

- **Multiple Scraping Strategies**: Uses different CSS selectors to adapt to website changes
- **Error Handling**: Comprehensive error handling with retry logic
- **Rate Limiting**: Built-in delays to avoid being blocked
- **Two Scraping Methods**: 
  - BeautifulSoup for fast, lightweight scraping
  - Selenium for JavaScript-heavy content
- **Robust Data Extraction**: Extracts title, price, and URL for each listing
- **JSON Export**: Saves results in structured JSON format
- **Logging**: Detailed logging for debugging and monitoring

## Prerequisites 📋

- Python 3.7+
- Required Python packages (install via requirements.txt)
- For Selenium version: ChromeDriver

## Installation 🚀

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/olx-car-cover-scraper.git
   cd olx-car-cover-scraper
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **For Selenium scraper, install ChromeDriver:**
   ```bash
   # macOS
   brew install chromedriver
   
   # Or download manually from:
   # https://chromedriver.chromium.org/
   ```

## Usage 💻

### BeautifulSoup Scraper (Recommended)
```bash
python olx_car_cover_scraper.py
```

### Selenium Scraper (For JavaScript-heavy content)
```bash
python selenium_scraper.py
```

## Output 📊

Both scrapers will:
1. Display results in the terminal
2. Save data to a JSON file (`car_covers.json` or `car_covers_selenium.json`)

Sample output format:
```json
[
  {
    "title": "Waterproof Car Cover for Sedan",
    "price": "₹ 1,200",
    "url": "https://www.olx.in/item/waterproof-car-cover-sedan-iid-123456"
  }
]
```

## Project Structure 📁

```
olx-car-cover-scraper/
├── README.md                    # This file
├── requirements.txt             # Python dependencies
├── olx_car_cover_scraper.py    # Main BeautifulSoup scraper
├── selenium_scraper.py         # Selenium-based scraper
└── car_covers.json             # Output file (generated)
```

## How It Works 🔧

### BeautifulSoup Scraper
1. **Multiple Strategies**: Uses 4 different CSS selector strategies
2. **Retry Logic**: Attempts failed requests up to 3 times
3. **Rate Limiting**: Random delays between requests (1-3 seconds)
4. **Fallback Extraction**: Generic text extraction if all strategies fail

### Selenium Scraper
1. **Browser Automation**: Uses Chrome in headless mode
2. **Dynamic Content**: Handles JavaScript-loaded content
3. **Wait Strategies**: Waits for elements to load properly
4. **Resource Management**: Properly closes browser instances

## Error Handling 🛠️

The scrapers handle various scenarios:
- Network timeouts and connection errors
- Website structure changes
- Rate limiting and blocking
- Missing elements
- Invalid data

## Customization ⚙️

### Changing Search Terms
Modify the `search_url` in either scraper:
```python
self.search_url = "https://www.olx.in/items/q-your-search-term"
```

### Adding New Selectors
Add new strategies to the `selector_strategies` list:
```python
{
    "container": "your-container-selector",
    "title": "your-title-selector",
    "price": "your-price-selector",
    "link": "your-link-selector"
}
```

### Adjusting Delays
Modify delay ranges in the code:
```python
time.sleep(random.uniform(1, 3))  # 1-3 seconds
```

## Troubleshooting 🐛

### Common Issues

1. **No results found**
   - OLX may have changed their HTML structure
   - Try the Selenium version
   - Check if there are actual listings on the website

2. **ChromeDriver errors**
   - Install ChromeDriver: `brew install chromedriver`
   - Ensure ChromeDriver is in your PATH

3. **Connection refused**
   - OLX may be blocking your IP
   - Try using a VPN
   - Increase delays between requests

4. **ImportError for Selenium**
   - Install selenium: `pip install selenium`
   - Install ChromeDriver

### Debugging Tips

- Enable debug logging by changing log level:
  ```python
  logging.basicConfig(level=logging.DEBUG)
  ```
- Run Selenium in non-headless mode:
  ```python
  scraper = SeleniumOLXScraper(headless=False)
  ```

## Legal and Ethical Considerations ⚖️

- **Respect robots.txt**: Check OLX's robots.txt file
- **Rate Limiting**: Don't overwhelm the server with requests
- **Terms of Service**: Comply with OLX's terms of service
- **Personal Use**: This tool is for educational/personal use only
- **Data Usage**: Respect the scraped data and privacy

## Future Enhancements 🚀

- [ ] Scrapy integration for large-scale scraping
- [ ] Database storage (SQLite/PostgreSQL)
- [ ] Email notifications for new listings
- [ ] Price tracking and alerts
- [ ] GUI interface
- [ ] Docker containerization
- [ ] API endpoint creation

## Dependencies 📦

- `requests`: HTTP library
- `beautifulsoup4`: HTML parsing
- `selenium`: Web browser automation
- `lxml`: XML/HTML parser (optional but recommended)

## Contributing 🤝

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License 📝

This project is licensed under the MIT License - see the LICENSE file for details.

## Disclaimer ⚠️

This tool is for educational purposes only. The authors are not responsible for any misuse of this tool. Please respect website terms of service and applicable laws.

## Support 💬

If you encounter any issues or have questions:
1. Check the troubleshooting section
2. Open an issue on GitHub
3. Ensure you're using the latest version

---

**Happy Scraping! 🎉**

*Made with ❤️ for the Python scraping community*
