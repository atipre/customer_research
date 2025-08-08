# AI Pharmacy Scraper Documentation

## Overview

The AI Pharmacy Scraper is a comprehensive web scraping tool that extracts structured data from pharmacy websites using multiple strategies and AI-powered data extraction. It combines web crawling with local AI models to automatically gather pharmacy information including locations, services, contact details, and staff information.

## Features

- **Multiple Scraping Strategies**: Comprehensive, Intelligent, Hybrid, and Playwright-based approaches
- **AI-Powered Data Extraction**: Uses local DeepSeek R1 model for intelligent data parsing
- **Multi-Location Detection**: Automatically counts and extracts multiple pharmacy locations
- **CSV Export**: Generates standardized CSV output for easy data analysis
- **Cloudflare Bypass**: Playwright integration for handling protected websites
- **Robust Error Handling**: Graceful fallbacks and retry mechanisms

## Installation

### Prerequisites

1. **Python 3.8+** with virtual environment
2. **llama.cpp** with DeepSeek R1 model
3. **Playwright browser binaries**

### Setup

```bash
# Clone and setup environment
git clone <repository>
cd pharmacy-scraper
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
pip install playwright
python -m playwright install chromium

# Setup local AI model
cd llama.cpp
./build/bin/llama-server -m ../models/deepseek-r1-8b-q4_k_m.gguf --port 8080 -c 2048 &
```

## Architecture

### Core Components

#### 1. AIPharmacyScraper Class
Main orchestrator that provides multiple scraping strategies:

```python
from src.ai_pharmacy_scraper import AIPharmacyScraper

scraper = AIPharmacyScraper()
```

#### 2. Scraping Methods

**a) Comprehensive Scraping** (`scrape_pharmacy_comprehensive`)
- Manual URL pattern testing (`/about`, `/services`, `/locations`, etc.)
- Sitemap fallback for additional content discovery
- Best for traditional pharmacy websites

**b) Intelligent Scraping** (`scrape_pharmacy_intelligent`) 
- Uses crawl4ai's `best_first` strategy
- Keyword-weighted page discovery
- Optimized for multi-location detection
- Fast but may fail on JavaScript-heavy sites

**c) Hybrid Scraping** (`scrape_pharmacy_hybrid`)
- Attempts intelligent crawling first
- Falls back to manual URL patterns if insufficient content
- Balance between speed and reliability

**d) Playwright Scraping** (`scrape_pharmacy_playwright`)
- Full browser automation with JavaScript execution
- Cookie consent handling
- Best for protected or dynamic websites
- Tries all page patterns without early stopping

### Data Flow

```
Website URL → Scraping Strategy → Content Extraction → AI Processing → CSV Output
```

1. **Content Extraction**: Multiple pages scraped and combined
2. **AI Processing**: Local DeepSeek model extracts structured data
3. **Field Mapping**: Standardizes AI output to consistent CSV format
4. **Location Counting**: Specialized counting for multi-location pharmacies

## Usage Examples

### Single Pharmacy Scraping

```python
import asyncio
from src.ai_pharmacy_scraper import AIPharmacyScraper

async def scrape_single_pharmacy():
    scraper = AIPharmacyScraper()
    
    # Choose your strategy
    result = await scraper.scrape_pharmacy_playwright(
        "https://example-pharmacy.com", 
        max_pages=10
    )
    
    print(f"Pharmacy: {result['Name']}")
    print(f"Locations: {result['Number of locations']}")
    print(f"Services: {result['Services Offered']}")

asyncio.run(scrape_single_pharmacy())
```

### Bulk CSV Generation

```python
async def bulk_scrape():
    scraper = AIPharmacyScraper()
    
    urls = [
        "https://pharmacy1.com",
        "https://pharmacy2.com",
        "https://pharmacy3.com"
    ]
    
    # Bulk scraping with CSV output
    csv_file = await scraper.bulk_scrape_to_csv_intelligent(
        urls, 
        "pharmacy_results.csv",
        max_pages_per_site=5
    )
    
    print(f"Results saved to: {csv_file}")

asyncio.run(bulk_scrape())
```

### Quick Testing

```bash
# Test single pharmacy with Playwright
python test_custom_playwright.py example-pharmacy.com

# Automatically generates CSV with timestamp
# Output: playwright_example-pharmacy.com_20250804_123456.csv
```

## Output Format

### CSV Structure

| Field | Description | Example |
|-------|-------------|---------|
| `Name` | Clean pharmacy name | "Guardian Pharmacy" |
| `Website` | Full website URL | "https://guardianpharmacy.com" |
| `Number of locations` | Count of pharmacy locations | "26" |
| `Location` | Address(es) separated by " \| " | "123 Main St, City, ST 12345 \| 456 Oak Ave, Town, ST 67890" |
| `Store` | Type of pharmacy | "Compounding Pharmacy" |
| `Store Hours` | Operating hours | "Mon-Fri: 9AM-6PM, Sat: 9AM-2PM" |
| `Treatments/Therapeutic` | Medical specialties | "Compounding, Pain Management, Hormone Therapy" |
| `Services Offered` | Available services | "Delivery, Consultations, Compounding" |
| `States` | States where they operate | "CA, NV, AZ" |
| `Additional Notes` | Extra information | "Family-owned since 1985" |
| `People` | Staff information or phone | "Dr. Smith, PharmD \| (555) 123-4567" |

### Field Mapping

The AI might return non-standard field names, which are automatically mapped:

```python
field_mapping = {
    'Number_of_locations': 'Number of locations',
    'Services_offered': 'Services Offered',
    'Store_hours': 'Store Hours',
    'Contact_information': 'People',
    # ... additional mappings
}
```

## Configuration

### AI Model Settings

```python
# In AIPharmacyScraper.__init__()
self.client = openai.OpenAI(
    api_key="not-needed-for-local",
    base_url="http://localhost:8080/v1"  # Local llama.cpp server
)
```

### Scraping Parameters

```python
# Playwright scraping configuration
await scraper.scrape_pharmacy_playwright(
    website_url="https://example.com",
    max_pages=10  # Number of pages to scrape
)

# Page patterns tried in order
page_patterns = [
    "",  # Homepage
    "/about", "/about-us",
    "/services", "/our-services", 
    "/locations", "/location", "/stores",
    "/contact", "/contact-us",
    "/staff", "/team", "/our-team",
    "/hours", "/store-hours"
]
```

### Content Processing

```python
# Content truncation for AI processing
if len(content) > 8000:
    # Prioritize location-specific content
    content = homepage_content[:2000] + location_sections[:6000]
```

## Troubleshooting

### Common Issues

#### 1. AI Model Not Responding
```bash
# Check if llama.cpp server is running
curl -s http://localhost:8080/v1/models

# Restart server if needed
cd llama.cpp
./build/bin/llama-server -m ../models/deepseek-r1-8b-q4_k_m.gguf --port 8080 -c 2048 &
```

#### 2. Playwright Timeout Errors
```python
# Increase timeout for slow websites
await page.goto(url, timeout=60000)  # 60 seconds
```

#### 3. Missing Location Data
- Site might use JavaScript loading
- Cookie consent blocking content
- Locations on separate subdomain

#### 4. Empty CSV Fields
- AI couldn't parse content format
- Check content preview in logs
- Website might be blocking scraping

### Debug Mode

Enable detailed logging:

```python
import logging
logging.getLogger('ai_pharmacy_scraper').setLevel(logging.DEBUG)
```

## Performance Optimization

### Strategy Selection Guide

| Website Type | Recommended Strategy | Speed | Reliability |
|--------------|---------------------|-------|-------------|
| Simple HTML | `comprehensive` | Medium | High |
| Modern/Standard | `intelligent` | Fast | Medium |
| JavaScript-heavy | `playwright` | Slow | High |
| Protected/Cloudflare | `playwright` | Slow | Medium |
| Unknown | `hybrid` | Medium | High |

### Bulk Scraping Tips

1. **Rate Limiting**: Built-in delays prevent IP blocking
2. **Batch Processing**: Process 10-20 sites at a time
3. **Error Recovery**: Failed sites don't stop entire batch
4. **Resume Capability**: Save progress and resume from failures

## API Reference

### Core Methods

#### `scrape_pharmacy_comprehensive(website_url: str) -> Dict[str, Any]`
Traditional scraping with manual URL patterns and sitemap fallback.

#### `scrape_pharmacy_intelligent(website_url: str, max_pages: int = 5) -> Dict[str, Any]`
AI-guided page discovery with keyword weighting.

#### `scrape_pharmacy_hybrid(website_url: str, max_pages: int = 5) -> Dict[str, Any]`
Intelligent first, manual fallback strategy.

#### `scrape_pharmacy_playwright(website_url: str, max_pages: int = 10) -> Dict[str, Any]`
Full browser automation with JavaScript support.

#### `bulk_scrape_to_csv_intelligent(urls: List[str], output_file: str, max_pages_per_site: int = 5) -> str`
Bulk processing with intelligent strategy.

### Utility Methods

#### `_extract_with_ai(website_url: str, content: str) -> Dict[str, Any]`
AI-powered data extraction with field mapping.

#### `_count_locations_only(location_content: str) -> str`
Focused address counting for multi-location detection.

#### `_empty_pharmacy_data(website_url: str) -> Dict[str, Any]`
Fallback data structure for failed extractions.

## Advanced Usage

### Custom Field Mapping

```python
# Extend field mapping for specific pharmacy chains
additional_mapping = {
    'store_count': 'Number of locations',
    'business_hours': 'Store Hours',
    'contact_info': 'People'
}
```

### Content Filtering

```python
# Custom content preprocessing
def preprocess_content(content: str) -> str:
    # Remove advertisements, banners, etc.
    clean_content = remove_ads(content)
    return clean_content
```

### AI Prompt Customization

```python
# Modify extraction prompt for specific needs
custom_prompt = """
Extract pharmacy data focusing on:
- Compounding services
- Veterinary medications
- Hormone therapy capabilities
"""
```

## Contributing

### Adding New Scraping Strategies

1. Create new method in `AIPharmacyScraper` class
2. Follow naming convention: `scrape_pharmacy_<strategy>`
3. Return standardized dictionary format
4. Add corresponding bulk method if needed

### Testing

```python
# Unit tests
pytest tests/

# Integration tests
python test_custom_playwright.py <test-url>
```

## License

[Specify your license here]

## Support

For issues and questions:
1. Check troubleshooting section
2. Review logs for error details  
3. Test with different scraping strategies
4. Verify AI model server status

---

*Last updated: January 2025*