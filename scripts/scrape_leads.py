"""
Multi-source web scraper for collecting Algerian electrical engineering companies.
Supports multiple business directories and websites.
"""

import sys
import os
import time
import random
import logging
from typing import List, Dict, Optional
from urllib.parse import urljoin, quote
import re

import requests
from bs4 import BeautifulSoup

# Add parent directory to path to import config and utils
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import config
from utils import helpers


# Set up logging
logger = helpers.setup_logging(config.LOG_FILE, config.LOG_LEVEL)


# ============================================================================
# SCRAPER CONFIGURATIONS FOR DIFFERENT SOURCES
# ============================================================================

SCRAPERS = {
    "pagesjaunes_dz": {
        "name": "PagesJaunes DZ",
        "base_url": "https://www.pagesjaunes-dz.com",
        "search_url_template": "https://www.pagesjaunes-dz.com/recherche/{query}",
        "enabled": True
    },
    "ouedkniss": {
        "name": "Ouedkniss Annonces",
        "base_url": "https://www.ouedkniss.com",
        "search_url_template": "https://www.ouedkniss.com/annonces?q={query}",
        "enabled": True
    },
    "algerie_annonces": {
        "name": "Algérie Annonces",
        "base_url": "https://www.algerie-annonces.com",
        "search_url_template": "https://www.algerie-annonces.com/recherche?q={query}",
        "enabled": True
    },
    "google_search": {
        "name": "Google Search (Algeria)",
        "base_url": "https://www.google.com",
        "search_url_template": "https://www.google.com/search?q={query}+algerie&gl=dz",
        "enabled": False  # Requires more careful handling
    }
}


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
        'Accept-Language': 'fr-DZ,fr;q=0.9,ar;q=0.8,en;q=0.7',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
    }
    
    for attempt in range(retries):
        try:
            logger.info(f"Fetching: {url} (attempt {attempt + 1}/{retries})")
            response = requests.get(
                url,
                headers=headers,
                timeout=config.REQUEST_TIMEOUT,
                verify=False  # For corporate proxies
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


def extract_email_from_text(text: str) -> Optional[str]:
    """Extract email address from text using regex."""
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    match = re.search(email_pattern, text)
    return match.group(0) if match else None


def extract_phone_from_text(text: str) -> Optional[str]:
    """Extract Algerian phone number from text."""
    # Algerian phone patterns: +213, 0, or direct
    phone_patterns = [
        r'\+213\s?\d{1,3}\s?\d{2}\s?\d{2}\s?\d{2}\s?\d{2}',
        r'0\d{1,3}\s?\d{2}\s?\d{2}\s?\d{2}\s?\d{2}',
        r'\d{10}'
    ]
    
    for pattern in phone_patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(0)
    return None


def parse_generic_listing(html: str, source: str) -> List[Dict[str, str]]:
    """
    Generic parser that attempts to extract company information from any HTML.
    
    Args:
        html: HTML content to parse
        source: Source identifier
    
    Returns:
        List of dictionaries containing company information
    """
    soup = BeautifulSoup(html, 'lxml')
    companies = []
    
    # Common selectors for business listings
    potential_selectors = [
        'div.listing-item',
        'div.result-item',
        'div.company-card',
        'article',
        'div.search-result',
        'div.annonce',
        'li.result',
        'div.business-listing'
    ]
    
    listings = []
    for selector in potential_selectors:
        try:
            found = soup.select(selector)
            if found and len(found) > len(listings):
                listings = found
        except:
            continue
    
    if not listings:
        # Fallback: find all divs with certain classes
        listings = soup.find_all(['div', 'article', 'li'], class_=re.compile(r'(result|listing|company|annonce|card)', re.I))
    
    logger.info(f"Found {len(listings)} potential listings from {source}")
    
    for listing in listings:
        try:
            company_data = {
                'Company': '',
                'ContactName': '',
                'Email': '',
                'Phone': '',
                'Website': '',
                'LinkedIn': '',
                'GeneratedEmail': '',
                'Source': source
            }
            
            # Extract company name
            name_tags = ['h2', 'h3', 'h4', 'h5', 'a']
            for tag in name_tags:
                name_elem = listing.find(tag, class_=re.compile(r'(title|name|company|heading)', re.I))
                if name_elem:
                    company_data['Company'] = helpers.clean_text(name_elem.get_text())
                    break
            
            # If no name found, try first heading or strong tag
            if not company_data['Company']:
                name_elem = listing.find(['h1', 'h2', 'h3', 'h4', 'strong'])
                if name_elem:
                    company_data['Company'] = helpers.clean_text(name_elem.get_text())
            
            # Extract all text for email/phone extraction
            listing_text = listing.get_text()
            
            # Extract email
            email_elem = listing.find('a', href=re.compile(r'mailto:', re.I))
            if email_elem:
                email = email_elem.get('href', '').replace('mailto:', '')
                if helpers.validate_email(email):
                    company_data['Email'] = email
            else:
                # Try to find email in text
                email = extract_email_from_text(listing_text)
                if email and helpers.validate_email(email):
                    company_data['Email'] = email
            
            # Extract phone
            phone_elem = listing.find(['a', 'span'], href=re.compile(r'tel:', re.I))
            if phone_elem:
                phone_text = phone_elem.get_text() if phone_elem.get_text() else phone_elem.get('href', '')
                company_data['Phone'] = helpers.clean_text(phone_text.replace('tel:', ''))
            else:
                # Try to find phone in text
                phone = extract_phone_from_text(listing_text)
                if phone:
                    company_data['Phone'] = helpers.clean_text(phone)
            
            # Extract website
            website_elem = listing.find('a', class_=re.compile(r'(website|site|url|link)', re.I))
            if website_elem:
                website = website_elem.get('href', '')
                if website and not website.startswith('mailto:') and not website.startswith('tel:'):
                    company_data['Website'] = website
            
            # Extract LinkedIn
            linkedin_elem = listing.find('a', href=re.compile(r'linkedin\.com', re.I))
            if linkedin_elem:
                company_data['LinkedIn'] = linkedin_elem.get('href', '')
            
            # Only add if we have at least a company name
            if company_data['Company'] and len(company_data['Company']) > 2:
                companies.append(company_data)
                logger.debug(f"Extracted from {source}: {company_data['Company']}")
            
        except Exception as e:
            logger.warning(f"Error parsing listing from {source}: {e}")
            continue
    
    return companies


def scrape_source(source_key: str, query: str, max_pages: int = 5) -> List[Dict[str, str]]:
    """
    Scrape a specific source for companies.
    
    Args:
        source_key: Key from SCRAPERS dict
        query: Search query
        max_pages: Maximum pages to scrape
    
    Returns:
        List of companies found
    """
    if source_key not in SCRAPERS or not SCRAPERS[source_key]['enabled']:
        logger.warning(f"Source {source_key} not available or disabled")
        return []
    
    source = SCRAPERS[source_key]
    logger.info(f"\n{'='*60}")
    logger.info(f"Scraping: {source['name']}")
    logger.info(f"{'='*60}")
    
    all_companies = []
    
    # Build search URL
    encoded_query = quote(query)
    base_search_url = source['search_url_template'].format(query=encoded_query)
    
    for page in range(1, max_pages + 1):
        # Construct page URL (different sites have different pagination)
        if page == 1:
            url = base_search_url
        else:
            # Common pagination patterns
            url = f"{base_search_url}?page={page}"
        
        # Fetch page
        html = fetch_page(url)
        if not html:
            logger.warning(f"Failed to fetch page {page} from {source['name']}")
            break
        
        # Parse listings
        companies = parse_generic_listing(html, source['name'])
        
        if not companies:
            logger.info(f"No companies found on page {page} from {source['name']}")
            break
        
        logger.info(f"Found {len(companies)} companies on page {page} from {source['name']}")
        all_companies.extend(companies)
        
        # Respectful delay
        if page < max_pages:
            delay = random.uniform(config.MIN_DELAY, config.MAX_DELAY)
            logger.info(f"Waiting {delay:.2f} seconds before next request...")
            time.sleep(delay)
    
    logger.info(f"Total from {source['name']}: {len(all_companies)} companies")
    return all_companies


def scrape_all_sources(query: str, max_pages_per_source: int = 5) -> List[Dict[str, str]]:
    """
    Scrape all enabled sources for companies.
    
    Args:
        query: Search query
        max_pages_per_source: Max pages to scrape per source
    
    Returns:
        Combined list of all companies from all sources
    """
    logger.info("="*60)
    logger.info("MULTI-SOURCE SCRAPING STARTED")
    logger.info("="*60)
    logger.info(f"Search query: {query}")
    logger.info(f"Max pages per source: {max_pages_per_source}")
    
    all_companies = []
    
    # Scrape each enabled source
    for source_key, source_config in SCRAPERS.items():
        if source_config['enabled']:
            try:
                companies = scrape_source(source_key, query, max_pages_per_source)
                all_companies.extend(companies)
                
                # Delay between sources
                if len(SCRAPERS) > 1:
                    delay = random.uniform(3, 7)
                    logger.info(f"Waiting {delay:.2f} seconds before next source...")
                    time.sleep(delay)
                    
            except Exception as e:
                logger.error(f"Error scraping {source_config['name']}: {e}")
                continue
    
    # Remove duplicates based on company name
    unique_companies = []
    seen_names = set()
    
    for company in all_companies:
        name_lower = company['Company'].lower().strip()
        if name_lower not in seen_names:
            seen_names.add(name_lower)
            unique_companies.append(company)
        else:
            logger.debug(f"Duplicate removed: {company['Company']}")
    
    logger.info(f"\n{'='*60}")
    logger.info(f"MULTI-SOURCE SCRAPING COMPLETE")
    logger.info(f"{'='*60}")
    logger.info(f"Total companies found: {len(all_companies)}")
    logger.info(f"Unique companies: {len(unique_companies)}")
    logger.info(f"Duplicates removed: {len(all_companies) - len(unique_companies)}")
    logger.info(f"{'='*60}\n")
    
    return unique_companies


def main():
    """
    Main function to run the multi-source scraper.
    """
    logger.info("="*60)
    logger.info("ELECTRICAL OUTREACH - MULTI-SOURCE WEB SCRAPER")
    logger.info("="*60)
    
    try:
        # Scrape from all sources
        companies = scrape_all_sources(
            query=config.SEARCH_QUERY,
            max_pages_per_source=config.MAX_PAGES
        )
        
        if not companies:
            logger.warning("No companies found from any source.")
            logger.warning("This might be due to:")
            logger.warning("1. Website structure changes")
            logger.warning("2. Network/firewall issues")
            logger.warning("3. Incorrect search query")
            return
        
        # Save to CSV
        logger.info(f"Saving {len(companies)} companies to {config.LEADS_CSV_PATH}")
        
        # Add additional columns if not present
        fieldnames = ['Company', 'ContactName', 'Email', 'Phone', 'Website', 'LinkedIn', 'Source', 'GeneratedEmail']
        helpers.write_csv(companies, config.LEADS_CSV_PATH, fieldnames=fieldnames)
        
        # Print summary
        logger.info("\n" + "="*60)
        logger.info("SCRAPING SUMMARY")
        logger.info("="*60)
        logger.info(f"Total companies scraped: {len(companies)}")
        logger.info(f"Companies with email: {sum(1 for c in companies if c.get('Email'))}")
        logger.info(f"Companies with phone: {sum(1 for c in companies if c.get('Phone'))}")
        logger.info(f"Companies with website: {sum(1 for c in companies if c.get('Website'))}")
        
        # Summary by source
        logger.info("\nBy Source:")
        sources = {}
        for company in companies:
            source = company.get('Source', 'Unknown')
            sources[source] = sources.get(source, 0) + 1
        
        for source, count in sources.items():
            logger.info(f"  - {source}: {count} companies")
        
        logger.info(f"\nData saved to: {config.LEADS_CSV_PATH}")
        logger.info("="*60)
        
    except Exception as e:
        logger.error(f"Error in main scraper: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
