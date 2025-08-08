# AI Pharmacy Scraper - Quick Reference

## Strategy Selection Guide

| Scenario | Strategy | Command | Speed | Reliability |
|----------|----------|---------|-------|-------------|
| Unknown site type | `hybrid` | `scraper.scrape_pharmacy_hybrid()` | Medium | High |
| Simple HTML site | `comprehensive` | `scraper.scrape_pharmacy_comprehensive()` | Medium | High |
| Modern standard site | `intelligent` | `scraper.scrape_pharmacy_intelligent()` | Fast | Medium |
| Protected/JS-heavy | `playwright` | `scraper.scrape_pharmacy_playwright()` | Slow | High |

## Quick Commands

### Single Site Testing
```bash
# Test any pharmacy with Playwright (most reliable)
python test_custom_playwright.py example-pharmacy.com

# Output: playwright_example-pharmacy.com_TIMESTAMP.csv
```

### Bulk Processing
```python
# Quick bulk scrape
urls = ["site1.com", "site2.com", "site3.com"]
csv_file = await scraper.bulk_scrape_to_csv_intelligent(urls, "results.csv")
```

## Common Issues & Solutions

| Problem | Solution |
|---------|----------|
| "No content extracted" | Try `playwright` strategy |
| "Connection error" | Check if AI server is running: `curl localhost:8080/v1/models` |
| "Only found 1 location" | Site may use JavaScript - use `playwright` |
| "Cookie policy text" | Enable cookie handling in Playwright |
| "Timeout errors" | Increase `max_pages` or check network |

## Field Mapping Quick Reference

| AI Output | CSV Field |
|-----------|-----------|
| `Number_of_locations` | `Number of locations` |
| `Services_offered` | `Services Offered` |
| `Store_hours` | `Store Hours` |
| `Contact_information` | `People` |

## Server Commands

```bash
# Start AI server
cd llama.cpp
./build/bin/llama-server -m ../models/deepseek-r1-8b-q4_k_m.gguf --port 8080 -c 2048 &

# Check server status
curl -s http://localhost:8080/v1/models | head -5

# Stop server
pkill llama-server
```

## Page Patterns Tested

Default patterns tried by all strategies:
- `/` (homepage)
- `/about`, `/about-us`
- `/services`, `/our-services`
- `/locations`, `/location`, `/stores`
- `/contact`, `/contact-us`
- `/staff`, `/team`, `/our-team`
- `/hours`, `/store-hours`

## Output Format

Standard CSV columns:
1. `Name` - Pharmacy name
2. `Website` - Full URL
3. `Number of locations` - Location count
4. `Location` - Addresses (separated by " | ")
5. `Store` - Store type
6. `Store Hours` - Operating hours
7. `Treatments/Therapeutic` - Medical specialties
8. `Services Offered` - Available services
9. `States` - Operating states
10. `Additional Notes` - Extra info
11. `People` - Staff/contact info

## Performance Tips

- **Start with `hybrid`** for unknown sites
- **Use `intelligent`** for bulk processing of standard sites
- **Use `playwright`** only when others fail
- **Process 10-20 sites** per batch for optimal performance
- **Monitor logs** for strategy effectiveness