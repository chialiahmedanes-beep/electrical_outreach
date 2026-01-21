"""
Web scraper for collecting Algerian electrical engineering companies.
Scrapes PagesJaunes DZ for "bureau d'étude électrique" listings.
"""

import sys
import os
import time
import random
import logging
from typing import List, Dict, Optional
from urllib.parse import urljoin, quote

import requests
from bs4 import BeautifulSoup

# Add parent directory to path to import config and utils
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import config
from utils import helpers


# Set up logging
logger = helpers.setup_logging(config.LOG_FILE, config.LOG_LEVEL)


def fetch_page(url: str, retries: int = 3) -> Optional[str]:
    """
    Fetch HTML content from a URL with retry logic.
    
    Args:
        url: URL to fetch
        retries: Number of retry attempts on failure
    
    Returns:
        HTML content as string, or None if failed
    """
    headers = {
        'User-Agent': config.USER_AGENT,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'fr-DZ,fr;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
    }
    
    for attempt in range(retries):
        try:
            logger.info(f"Fetching: {url} (attempt {attempt + 1}/{retries})")
            response = requests.get(
                url,
                headers=headers,
                timeout=config.REQUEST_TIMEOUT
            )
            response.raise_for_status()
            
            logger.info(f"Successfully fetched {url}")
            return response.text
            
        except requests.exceptions.RequestException as e:
            logger.warning(f"Error fetching {url}: {e}")
            if attempt < retries - 1:
                wait_time = (attempt + 1) * 2
                logger.info(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                logger.error(f"Failed to fetch {url} after {retries} attempts")
                return None


def parse_listing(html: str) -> List[Dict[str, str]]:
    """
    Parse HTML and extract company information from listings.
    
    Args:
        html: HTML content to parse
    
    Returns:
        List of dictionaries containing company information
    """
    soup = BeautifulSoup(html, 'lxml')
    companies = []
    
    # Note: The actual CSS selectors will depend on the website structure
    # This is a template that should be adjusted based on actual HTML structure
    
    # Find all listing containers (adjust selector based on actual site)
    listings = soup.find_all('div', class_='listing-item')  # Placeholder selector
    
    if not listings:
        # Try alternative selectors
        listings = soup.find_all('article')
        
    logger.info(f"Found {len(listings)} potential listings on page")
    
    for listing in listings:
        try:
            company_data = {
                'Company': '',
                'ContactName': '',
                'Email': '',
                'Phone': '',
                'Website': '',
                'LinkedIn': '',
                'GeneratedEmail': ''
            }
            
            # Extract company name (adjust selector)
            name_elem = listing.find(['h2', 'h3', 'h4'], class_=['title', 'name', 'company-name'])
            if name_elem:
                company_data['Company'] = helpers.clean_text(name_elem.get_text())
            
            # Extract phone number
            phone_elem = listing.find(['a', 'span'], class_=['phone', 'tel', 'telephone'])
            if phone_elem:
                phone_text = phone_elem.get_text() if phone_elem.get_text() else phone_elem.get('href', '')
                company_data['Phone'] = helpers.clean_text(phone_text.replace('tel:', ''))
            
            # Extract email
            email_elem = listing.find('a', href=lambda x: x and 'mailto:' in x)
            if email_elem:
                email = email_elem.get('href', '').replace('mailto:', '')
                if helpers.validate_email(email):
                    company_data['Email'] = email
            
            # Extract website
            website_elem = listing.find('a', class_=['website', 'site', 'url'])
            if website_elem:
                website = website_elem.get('href', '')
                if website and not website.startswith('mailto:'):
                    company_data['Website'] = website
            
            # Extract LinkedIn (if present)
            linkedin_elem = listing.find('a', href=lambda x: x and 'linkedin.com' in str(x))
            if linkedin_elem:
                company_data['LinkedIn'] = linkedin_elem.get('href', '')
            
            # Extract contact name (often in description or details)
            contact_elem = listing.find(['span', 'div'], class_=['contact', 'manager', 'director'])
            if contact_elem:
                company_data['ContactName'] = helpers.clean_text(contact_elem.get_text())
            
            # Only add if we have at least a company name
            if company_data['Company']:
                companies.append(company_data)
                logger.debug(f"Extracted: {company_data['Company']}")
            
        except Exception as e:
            logger.warning(f"Error parsing listing: {e}")
            continue
    
    return companies


def build_search_url(query: str, page: int = 1) -> str:
    """
    Build search URL for PagesJaunes DZ.
    
    Args:
        query: Search query
        page: Page number
    
    Returns:
        Complete search URL
    """
    # Note: Adjust URL structure based on actual PagesJaunes DZ format
    # This is a common pattern, but may need adjustment
    encoded_query = quote(query)
    
    if page == 1:
        url = f"{config.BASE_URL}/recherche/{encoded_query}"
    else:
        url = f"{config.BASE_URL}/recherche/{encoded_query}?page={page}"
    
    return url


def scrape_all_pages(max_pages: Optional[int] = None) -> List[Dict[str, str]]:
    """
    Scrape multiple pages of search results.
    
    Args:
        max_pages: Maximum number of pages to scrape (None for unlimited)
    
    Returns:
        List of all companies found across all pages
    """
    all_companies = []
    page = 1
    max_pages = max_pages or config.MAX_PAGES or float('inf')
    
    logger.info(f"Starting scrape for: {config.SEARCH_QUERY}")
    logger.info(f"Maximum pages to scrape: {max_pages}")
    
    while page <= max_pages:
        logger.info(f"\n{'='*60}")
        logger.info(f"Scraping page {page}")
        logger.info(f"{'='*60}")
        
        # Build URL for current page
        url = build_search_url(config.SEARCH_QUERY, page)
        
        # Fetch page content
        html = fetch_page(url)
        
        if not html:
            logger.warning(f"Failed to fetch page {page}, stopping scrape")
            break
        
        # Parse listings from page
        companies = parse_listing(html)
        
        if not companies:
            logger.info(f"No companies found on page {page}, assuming end of results")
            break
        
        logger.info(f"Found {len(companies)} companies on page {page}")
        all_companies.extend(companies)
        
        # Check if there's a next page (adjust selector based on actual site)
        soup = BeautifulSoup(html, 'lxml')
        next_button = soup.find('a', class_=['next', 'pagination-next', 'page-next'])
        
        if not next_button and page < max_pages:
            logger.info("No 'next page' button found, assuming end of results")
            break
        
        page += 1
        
        # Respectful delay between requests
        if page <= max_pages:
            delay = random.uniform(config.MIN_DELAY, config.MAX_DELAY)
            logger.info(f"Waiting {delay:.2f} seconds before next request...")
            time.sleep(delay)
    
    logger.info(f"\n{'='*60}")
    logger.info(f"Scraping complete! Total companies found: {len(all_companies)}")
    logger.info(f"{'='*60}\n")
    
    return all_companies


def main():
    """
    Main function to run the scraper.
    """
    logger.info("="*60)
    logger.info("ELECTRICAL OUTREACH - WEB SCRAPER")
    logger.info("="*60)
    
    try:
        # Scrape companies
        companies = scrape_all_pages()
        
        if not companies:
            logger.warning("No companies found. Please check the website structure and selectors.")
            return
        
        # Save to CSV
        logger.info(f"Saving {len(companies)} companies to {config.LEADS_CSV_PATH}")
        helpers.write_csv(companies, config.LEADS_CSV_PATH)
        
        # Print summary
        logger.info("\n" + "="*60)
        logger.info("SCRAPING SUMMARY")
        logger.info("="*60)
        logger.info(f"Total companies scraped: {len(companies)}")
        logger.info(f"Companies with email: {sum(1 for c in companies if c.get('Email'))}")
        logger.info(f"Companies with phone: {sum(1 for c in companies if c.get('Phone'))}")
        logger.info(f"Companies with website: {sum(1 for c in companies if c.get('Website'))}")
        logger.info(f"Data saved to: {config.LEADS_CSV_PATH}")
        logger.info("="*60)
        
    except Exception as e:
        logger.error(f"Error in main scraper: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
