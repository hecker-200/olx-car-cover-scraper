#!/usr/bin/env python3
"""
OLX Car Cover Scraper
A web scraper to fetch car cover listings from OLX India
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import logging
from urllib.parse import urljoin
from typing import List, Dict, Optional
import random

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class OLXScraper:
    def __init__(self):
        self.base_url = "https://www.olx.in"
        self.search_url = "https://www.olx.in/items/q-car-cover"
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                         "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
        })
        
        # Multiple selector strategies to try
        self.selector_strategies = [
            # Strategy 1: Original selectors
            {
                "container": "div[data-aut-id='itemBox']",
                "title": "span[data-aut-id='itemTitle']",
                "price": "span[data-aut-id='itemPrice']",
                "link": "a"
            },
            # Strategy 2: Alternative class-based selectors
            {
                "container": "div._1fje",
                "title": "span._2tW1I",
                "price": "span._89yzn", 
                "link": "a"
            },
            # Strategy 3: More generic selectors
            {
                "container": "[data-aut-id*='item']",
                "title": "span[data-aut-id*='title'], h3, h2",
                "price": "span[data-aut-id*='price'], .price",
                "link": "a[href*='/item/']"
            },
            # Strategy 4: Very generic fallback
            {
                "container": "div[class*='item'], article",
                "title": "h1, h2, h3, span[class*='title']",
                "price": "span[class*='price'], div[class*='price']",
                "link": "a"
            }
        ]

    def get_page_content(self, url: str, retries: int = 3) -> Optional[BeautifulSoup]:
        """Fetch page content with retry logic and error handling"""
        for attempt in range(retries):
            try:
                logger.info(f"Fetching page (attempt {attempt + 1}/{retries}): {url}")
                
                # Random delay to avoid being blocked
                time.sleep(random.uniform(1, 3))
                
                response = self.session.get(url, timeout=10)
                response.raise_for_status()
                
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, "html.parser")
                    logger.info(f"Successfully fetched page. Content length: {len(response.text)}")
                    return soup
                    
            except requests.exceptions.RequestException as e:
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
                if attempt < retries - 1:
                    wait_time = (attempt + 1) * 2
                    logger.info(f"Waiting {wait_time} seconds before retry...")
                    time.sleep(wait_time)
                else:
                    logger.error(f"All attempts failed for {url}")
                    
        return None

    def extract_listings_with_strategy(self, soup: BeautifulSoup, strategy: Dict[str, str]) -> List[Dict[str, str]]:
        """Try to extract listings using a specific selector strategy"""
        listings = []
        
        try:
            containers = soup.select(strategy["container"])
            logger.info(f"Found {len(containers)} containers with strategy")
            
            for container in containers:
                try:
                    # Extract title
                    title_elem = container.select_one(strategy["title"])
                    title = title_elem.get_text(strip=True) if title_elem else None
                    
                    # Extract price
                    price_elem = container.select_one(strategy["price"])
                    price = price_elem.get_text(strip=True) if price_elem else None
                    
                    # Extract link
                    link_elem = container.select_one(strategy["link"])
                    if link_elem and link_elem.get("href"):
                        link = urljoin(self.base_url, link_elem["href"])
                    else:
                        link = None
                    
                    # Only add if we have at least title and either price or link
                    if title and (price or link):
                        listings.append({
                            "title": title,
                            "price": price or "Price not available",
                            "url": link or "Link not available"
                        })
                        
                except Exception as e:
                    logger.debug(f"Error extracting data from container: {e}")
                    continue
                    
        except Exception as e:
            logger.warning(f"Strategy failed: {e}")
            
        return listings

    def scrape_car_covers(self) -> List[Dict[str, str]]:
        """Main scraping method with fallback strategies"""
        logger.info("Starting OLX car cover scraping...")
        
        soup = self.get_page_content(self.search_url)
        if not soup:
            logger.error("Failed to fetch page content")
            return []
        
        # Try each selector strategy
        for i, strategy in enumerate(self.selector_strategies):
            logger.info(f"Trying selector strategy {i + 1}...")
            listings = self.extract_listings_with_strategy(soup, strategy)
            
            if listings:
                logger.info(f"Strategy {i + 1} successful! Found {len(listings)} listings")
                return listings
            else:
                logger.info(f"Strategy {i + 1} found no listings, trying next strategy...")
        
        # If no strategies worked, try to extract any text that might be listings
        logger.warning("All strategies failed. Attempting generic text extraction...")
        return self.generic_text_extraction(soup)

    def generic_text_extraction(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Fallback method to extract any text that might be car cover related"""
        listings = []
        
        # Look for any text containing car cover keywords
        keywords = ["car cover", "vehicle cover", "auto cover", "protection cover"]
        
        all_text_elements = soup.find_all(string=True)
        relevant_texts = []
        
        for text in all_text_elements:
            text_lower = text.strip().lower()
            if any(keyword in text_lower for keyword in keywords) and len(text.strip()) > 10:
                relevant_texts.append(text.strip())
        
        if relevant_texts:
            logger.info(f"Found {len(relevant_texts)} potentially relevant text snippets")
            for i, text in enumerate(relevant_texts[:10]):  # Limit to first 10
                listings.append({
                    "title": text,
                    "price": "Price not extracted",
                    "url": "URL not extracted"
                })
        
        return listings

    def save_results(self, listings: List[Dict[str, str]], filename: str = "car_covers.json"):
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
            print("No listings found.")
            return
            
        print(f"\nFound {len(listings)} car cover listings:")
        print("-" * 60)
        
        for i, listing in enumerate(listings, 1):
            print(f"{i}. Title: {listing['title']}")
            print(f"   Price: {listing['price']}")
            print(f"   URL: {listing['url']}")
            print("-" * 60)


def main():
    """Main execution function"""
    scraper = OLXScraper()
    
    try:
        listings = scraper.scrape_car_covers()
        
        if listings:
            scraper.print_results(listings)
            scraper.save_results(listings)
            print(f"\n✅ Successfully scraped {len(listings)} listings!")
        else:
            print("\n❌ No listings found. This could be due to:")
            print("   - OLX has changed their HTML structure")
            print("   - The site is blocking automated requests")
            print("   - Network connectivity issues")
            print("   - No car cover listings available")
            print("\nConsider using Selenium for JavaScript-heavy sites.")
            
    except KeyboardInterrupt:
        print("\n⏹️  Scraping interrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        print(f"\n❌ Error occurred: {e}")


if __name__ == "__main__":
    main()
