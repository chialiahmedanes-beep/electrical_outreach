# Multi-Source Scraper Configuration

This document explains how to configure and use the multi-source scraper.

## Supported Sources

The scraper now supports multiple Algerian business directories:

### 1. PagesJaunes DZ
- **URL:** https://www.pagesjaunes-dz.com
- **Status:** ✅ Enabled by default
- **Coverage:** Comprehensive business directory

### 2. Ouedkniss
- **URL:** https://www.ouedkniss.com
- **Status:** ✅ Enabled by default
- **Coverage:** Popular classifieds and business listings

### 3. Algérie Annonces
- **URL:** https://www.algerie-annonces.com
- **Status:** ✅ Enabled by default
- **Coverage:** Business and service listings

### 4. Google Search (Algeria)
- **URL:** https://www.google.com
- **Status:** ⚠️ Disabled by default (requires careful handling)
- **Coverage:** Web-wide search

## How to Enable/Disable Sources

Edit `scripts/scrape_leads.py` and modify the `SCRAPERS` dictionary:

```python
SCRAPERS = {
    "pagesjaunes_dz": {
        "name": "PagesJaunes DZ",
        "base_url": "https://www.pagesjaunes-dz.com",
        "search_url_template": "https://www.pagesjaunes-dz.com/recherche/{query}",
        "enabled": True  # Change to False to disable
    },
    # ... other sources
}
```

## Features

### ✅ Multi-Source Scraping
- Scrapes from multiple websites automatically
- Combines results from all enabled sources

### ✅ Duplicate Removal
- Automatically removes duplicate companies
- Based on company name matching

### ✅ Source Tracking
- Each company is tagged with its source
- Helps identify which websites are most productive

### ✅ Generic Parser
- Adaptive parsing that works across different website structures
- Automatically detects common HTML patterns

### ✅ Email & Phone Extraction
- Uses regex to find emails and phone numbers in text
- Supports Algerian phone number formats (+213, 0xxx, etc.)

## Usage

Run the scraper as before:

```bash
cd scripts
python scrape_leads.py
```

The scraper will:
1. Search all enabled sources
2. Extract company information
3. Remove duplicates
4. Save to `data/leads.csv` with source information

## Output Format

The CSV now includes a `Source` column:

```csv
Company,ContactName,Email,Phone,Website,LinkedIn,Source,GeneratedEmail
ABC Electric,,contact@abc.dz,+213555123456,www.abc.dz,,PagesJaunes DZ,
XYZ Bureau,,info@xyz.dz,0661234567,,,Ouedkniss,
```

## Adding New Sources

To add a new Algerian business directory:

1. Add to the `SCRAPERS` dictionary:
```python
"new_source": {
    "name": "New Source Name",
    "base_url": "https://www.example.dz",
    "search_url_template": "https://www.example.dz/search?q={query}",
    "enabled": True
}
```

2. The generic parser will attempt to extract information automatically

3. For better results, you can customize the parser for specific sources

## Tips

- Start with 2-3 pages per source to test
- Increase `MAX_PAGES` in config.py for more results
- Check logs to see which sources are most productive
- Disable sources that don't return good results

## Troubleshooting

**No results from a source:**
- Website structure may have changed
- Check if the website is accessible
- Review logs for specific errors

**Too many duplicates:**
- Normal when scraping multiple sources
- The scraper automatically removes them

**Slow scraping:**
- Respectful delays are built-in (2-5 seconds)
- This is intentional to avoid overwhelming servers
