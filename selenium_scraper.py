#!/usr/bin/env python3
"""
OLX Car Cover Scraper - Selenium Version
A web scraper using Selenium to handle JavaScript-heavy content
"""

import json
import time
import logging
from typing import List, Dict, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SeleniumOLXScraper:
    def __init__(self, headless: bool = True):
        self.base_url = "https://www.olx.in"
        self.search_url = "https://www.olx.in/items/q-car-cover"
        self.headless = headless
        self.driver = None
        
        # Multiple selector strategies
        self.selector_strategies = [
            {
                "container": "div[data-aut-id='itemBox']",
                "title": "span[data-aut-id='itemTitle']",
                "price": "span[data-aut-id='itemPrice']",
                "link": "a"
            },
            {
                "container": "div._1fje",
                "title": "span._2tW1I",
                "price": "span._89yzn",
                "link": "a"
            },
            {
                "container": "[data-aut-id*='item']",
                "title": "span[data-aut-id*='title'], h3, h2",
                "price": "span[data-aut-id*='price'], .price",
                "link": "a[href*='/item/']"
            }
        ]

    def setup_driver(self) -> bool:
        """Setup Chrome WebDriver with appropriate options"""
        try:
            chrome_options = Options()
            
            if self.headless:
                chrome_options.add_argument("--headless")
            
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.implicitly_wait(10)
            logger.info("WebDriver setup successful")
            return True
            
        except Exception as e:
            logger.error(f"Failed to setup WebDriver: {e}")
            print("❌ ChromeDriver not found. Please install it:")
            print("   - brew install chromedriver (macOS)")
            print("   - Or download from https://chromedriver.chromium.org/")
            return False

    def load_page(self, url: str, wait_time: int = 10) -> bool:
        """Load page and wait for content"""
        try:
            logger.info(f"Loading page: {url}")
            self.driver.get(url)
            
            # Wait for page to load completely
            WebDriverWait(self.driver, wait_time).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Additional wait for dynamic content
            time.sleep(3)
            
            logger.info("Page loaded successfully")
            return True
            
        except TimeoutException:
            logger.error("Page load timeout")
            return False
        except Exception as e:
            logger.error(f"Error loading page: {e}")
            return False

    def extract_listings_selenium(self, strategy: Dict[str, str]) -> List[Dict[str, str]]:
        """Extract listings using Selenium with a specific strategy"""
        listings = []
        
        try:
            # Find all containers
            containers = self.driver.find_elements(By.CSS_SELECTOR, strategy["container"])
            logger.info(f"Found {len(containers)} containers with Selenium")
            
            for container in containers:
                try:
                    # Extract title
                    try:
                        title_elem = container.find_element(By.CSS_SELECTOR, strategy["title"])
                        title = title_elem.text.strip()
                    except NoSuchElementException:
                        title = None
                    
                    # Extract price
                    try:
                        price_elem = container.find_element(By.CSS_SELECTOR, strategy["price"])
                        price = price_elem.text.strip()
                    except NoSuchElementException:
                        price = None
                    
                    # Extract link
                    try:
                        link_elem = container.find_element(By.CSS_SELECTOR, strategy["link"])
                        link = link_elem.get_attribute("href")
                        if link and not link.startswith("http"):
                            link = self.base_url + link
                    except NoSuchElementException:
                        link = None
                    
                    # Only add if we have meaningful data
                    if title and (price or link):
                        listings.append({
                            "title": title,
                            "price": price or "Price not available",
                            "url": link or "Link not available"
                        })
                        
                except Exception as e:
                    logger.debug(f"Error extracting from container: {e}")
                    continue
                    
        except Exception as e:
            logger.warning(f"Selenium extraction strategy failed: {e}")
            
        return listings

    def scrape_car_covers(self) -> List[Dict[str, str]]:
        """Main scraping method using Selenium"""
        if not self.setup_driver():
            return []
        
        try:
            if not self.load_page(self.search_url):
                return []
            
            # Try each selector strategy
            for i, strategy in enumerate(self.selector_strategies):
                logger.info(f"Trying Selenium strategy {i + 1}...")
                listings = self.extract_listings_selenium(strategy)
                
                if listings:
                    logger.info(f"Selenium strategy {i + 1} successful! Found {len(listings)} listings")
                    return listings
                else:
                    logger.info(f"Selenium strategy {i + 1} found no listings")
            
            logger.warning("All Selenium strategies failed")
            return []
            
        finally:
            if self.driver:
                self.driver.quit()
                logger.info("WebDriver closed")

    def save_results(self, listings: List[Dict[str, str]], filename: str = "car_covers_selenium.json"):
        """Save results to JSON file"""
        try:
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(listings, f, ensure_ascii=False, indent=2)
            logger.info(f"Results saved to {filename}")
        except Exception as e:
            logger.error(f"Failed to save results: {e}")

    def print_results(self, listings: List[Dict[str, str]]):
        """Print results to console"""
        if not listings:
            print("No listings found with Selenium.")
            return
            
        print(f"\n🔍 Found {len(listings)} car cover listings using Selenium:")
        print("-" * 60)
        
        for i, listing in enumerate(listings, 1):
            print(f"{i}. Title: {listing['title']}")
            print(f"   Price: {listing['price']}")
            print(f"   URL: {listing['url']}")
            print("-" * 60)


def main():
    """Main execution function"""
    print("🤖 Starting Selenium-based OLX scraper...")
    print("Note: This requires ChromeDriver to be installed")
    
    scraper = SeleniumOLXScraper(headless=True)
    
    try:
        listings = scraper.scrape_car_covers()
        
        if listings:
            scraper.print_results(listings)
            scraper.save_results(listings)
            print(f"\n✅ Successfully scraped {len(listings)} listings with Selenium!")
        else:
            print("\n❌ No listings found with Selenium.")
            print("This could indicate:")
            print("   - OLX has sophisticated anti-bot measures")
            print("   - The selectors need updating")
            print("   - No car cover listings are available")
            
    except KeyboardInterrupt:
        print("\n⏹️  Scraping interrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        print(f"\n❌ Error occurred: {e}")


if __name__ == "__main__":
    main()
