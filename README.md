# AI Pharmacy Scraper - Customer Research Tool (WIP)

A comprehensive AI-powered web scraping tool designed for pharmacy customer research and data extraction. This tool combines multiple scraping strategies with local AI processing to automatically gather structured pharmacy information.

## 🚀 Features

- **Multiple Scraping Strategies**: Comprehensive, Intelligent, Hybrid, and Playwright-based approaches
- **AI-Powered Data Extraction**: Uses local DeepSeek R1 model for intelligent data parsing
- **Multi-Location Detection**: Automatically counts and extracts multiple pharmacy locations
- **CSV Export**: Generates standardized CSV output for easy analysis
- **Cloudflare Bypass**: Playwright integration for handling protected websites
- **Robust Error Handling**: Graceful fallbacks and retry mechanisms

## 📊 Scraping Strategies

| Strategy | Best For | Speed | Reliability | Use Case |
|----------|----------|-------|-------------|----------|
| **Comprehensive** | Traditional HTML sites | Medium | High | Established pharmacy chains |
| **Intelligent** | Standard websites | Fast | Medium | Bulk processing |
| **Hybrid** | Unknown site types | Medium | High | General use (recommended) |
| **Playwright** | Protected/JS-heavy sites | Slow | High | Modern pharmacy websites |

## 🛠️ Installation

### Prerequisites

- Python 3.8+
- llama.cpp with DeepSeek R1 model
- Playwright (for advanced scraping)

### Setup

```bash
# Clone repository
git clone https://github.com/yourusername/customer_research.git
cd customer_research

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
pip install playwright
python -m playwright install chromium

# Start local AI server
cd llama.cpp
./build/bin/llama-server -m ../models/deepseek-r1-8b-q4_k_m.gguf --port 8080 -c 2048 &
```

## 🎯 Quick Start

### Single Pharmacy Scraping

```python
from src.ai_pharmacy_scraper import AIPharmacyScraper
import asyncio

async def scrape_pharmacy():
    scraper = AIPharmacyScraper()
    
    # For most sites (recommended)
    result = await scraper.scrape_pharmacy_hybrid("https://example-pharmacy.com")
    
    # For protected/dynamic sites
    result = await scraper.scrape_pharmacy_playwright("https://protected-pharmacy.com")
    
    print(f"Pharmacy: {result['Name']}")
    print(f"Locations: {result['Number of locations']}")

asyncio.run(scrape_pharmacy())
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
    
    csv_file = await scraper.bulk_scrape_to_csv_intelligent(
        urls, 
        "pharmacy_results.csv",
        max_pages_per_site=5
    )
    
    print(f"Results saved to: {csv_file}")

asyncio.run(bulk_scrape())
```

### Command Line Testing

```bash
# Test single pharmacy (creates CSV automatically)
python test_custom_playwright.py example-pharmacy.com
```

## 📋 Output Format

Generated CSV contains standardized pharmacy data:

| Field | Description | Example |
|-------|-------------|---------|
| Name | Pharmacy name | "Guardian Pharmacy" |
| Website | Full URL | "https://guardianpharmacy.com" |
| Number of locations | Location count | "26" |
| Location | Addresses (separated by " \| ") | "123 Main St, City, ST \| 456 Oak Ave, Town, ST" |
| Store | Store type | "Compounding Pharmacy" |
| Store Hours | Operating hours | "Mon-Fri: 9AM-6PM, Sat: 9AM-2PM" |
| Treatments/Therapeutic | Medical specialties | "Compounding, Pain Management" |
| Services Offered | Available services | "Delivery, Consultations" |
| States | Operating states | "CA, NV, AZ" |
| Additional Notes | Extra information | "Family-owned since 1985" |
| People | Staff/contact info | "Dr. Smith, PharmD \| (555) 123-4567" |

## 🔧 Configuration

### Strategy Selection Guide

```python
# Choose strategy based on website type
if website_is_unknown:
    result = await scraper.scrape_pharmacy_hybrid(url)  # Recommended
elif website_has_cloudflare_protection:
    result = await scraper.scrape_pharmacy_playwright(url)
elif website_is_simple_html:
    result = await scraper.scrape_pharmacy_comprehensive(url)
elif bulk_processing_standard_sites:
    csv_file = await scraper.bulk_scrape_to_csv_intelligent(urls, "output.csv")
```

### AI Server Configuration

```bash
# Start DeepSeek R1 server
cd llama.cpp
./build/bin/llama-server -m ../models/deepseek-r1-8b-q4_k_m.gguf --port 8080 -c 2048 &

# Check server status
curl -s http://localhost:8080/v1/models
```

## 🔍 Troubleshooting

| Problem | Solution |
|---------|----------|
| "No content extracted" | Try Playwright strategy for JS-heavy sites |
| "Connection error" | Check AI server: `curl localhost:8080/v1/models` |
| "Only found 1 location" | Site may use JavaScript - use Playwright |
| "Cookie policy text" | Playwright automatically handles cookie banners |
| Timeout errors | Increase timeout or check network connectivity |

## 📚 Documentation

- **[Complete Documentation](AI_PHARMACY_SCRAPER_DOCS.md)** - Comprehensive guide with examples
- **[Quick Reference](QUICK_REFERENCE.md)** - Cheat sheet for common tasks

## 🎨 Architecture

```
Website URL → Strategy Selection → Content Extraction → AI Processing → CSV Output
     ↓              ↓                     ↓                ↓            ↓
[Input URL] → [Comprehensive/     → [Multi-page    → [DeepSeek  → [Standardized
              Intelligent/         content         R1 model     CSV with 
              Hybrid/              gathering]      extraction]   pharmacy data]
              Playwright]
```

## 🚀 Performance

- **Comprehensive**: 5-10 seconds per site, high reliability
- **Intelligent**: 3-7 seconds per site, good for bulk processing  
- **Hybrid**: 5-8 seconds per site, best balance of speed/reliability
- **Playwright**: 10-30 seconds per site, highest success rate

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **crawl4ai** - Web crawling framework
- **Playwright** - Browser automation
- **DeepSeek R1** - Local AI model for data extraction
- **llama.cpp** - Local AI model serving

---

**Built for comprehensive pharmacy customer research and competitive analysis.**
