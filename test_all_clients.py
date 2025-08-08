#!/usr/bin/env python3
"""
Test scraper on ALL URLs from Potential Clients CSV
Comprehensive test of the AI pharmacy scraper with intelligent and comprehensive options
"""

import asyncio
import sys
import os
import csv
from datetime import datetime
from urllib.parse import urlparse

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.ai_pharmacy_scraper import AIPharmacyScraper

def normalize_url(url):
    """Normalize URL by adding protocol if missing"""
    if not url or url.strip() == '':
        return None
        
    url = url.strip()
    
    # Skip if already has protocol
    if url.startswith('http://') or url.startswith('https://'):
        return url
    
    # Add https:// for domains
    if '.' in url and not url.startswith('www.'):
        return f'https://{url}'
    elif url.startswith('www.'):
        return f'https://{url}'
    
    return None

def extract_urls_from_csv(csv_file):
    """Extract pharmacy URLs from CSV file"""
    urls = []
    
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                name = row.get('Name', '').strip()
                website = row.get('Website', '').strip()
                
                if name and website:
                    normalized_url = normalize_url(website)
                    if normalized_url:
                        urls.append(normalized_url)
                        print(f"✅ {name} - {normalized_url}")
                    else:
                        print(f"❌ Invalid URL for {name}: {website}")
    
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return []
    
    return urls

async def main():
    print("🔬 PHARMACY SCRAPER - ALL CLIENTS TEST")
    print("=" * 50)
    
    # Extract URLs
    csv_file = 'Potential Clients - Sheet1.csv'
    urls = extract_urls_from_csv(csv_file)
    
    if not urls:
        print("❌ No valid URLs found in CSV file")
        return
    
    print(f"\n📊 Found {len(urls)} pharmacy URLs")
    print(f"📄 Source: {csv_file}")
    
    # Ask user for scraping strategy
    print("\n🚀 CHOOSE SCRAPING STRATEGY:")
    print("1. 🧠 INTELLIGENT (best-first, ~10 pages per site) - RECOMMENDED")
    print("2. 📚 COMPREHENSIVE (all pages, ~15+ pages per site)")
    print("3. 🎯 SINGLE TEST (test one pharmacy with intelligent)")
    
    while True:
        choice = input("\nEnter choice (1/2/3): ").strip()
        if choice in ['1', '2', '3']:
            break
        print("Please enter 1, 2, or 3")
    
    scraper = AIPharmacyScraper()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    if choice == '1':
        # Intelligent scraping
        print(f"\n🧠 Starting INTELLIGENT bulk scrape of {len(urls)} pharmacies...")
        print("⏱️ Estimated time: ~3-8 minutes total")
        print("🎯 Keywords prioritized: about, services, locations, contact, staff, hours")
        
        if input("\nProceed? (y/n): ").lower() != 'y':
            return
            
        output_file = f'all_clients_intelligent_{timestamp}.csv'
        result = await scraper.bulk_scrape_to_csv_intelligent(urls, output_file, max_pages_per_site=10)
        
    elif choice == '2':
        # Comprehensive scraping
        print(f"\n📚 Starting COMPREHENSIVE bulk scrape of {len(urls)} pharmacies...")
        print("⏱️ Estimated time: ~30-60 minutes total")
        print("📄 Will scrape all available pages per site")
        
        if input("\nThis will take a long time. Proceed? (y/n): ").lower() != 'y':
            return
            
        output_file = f'all_clients_comprehensive_{timestamp}.csv'
        result = await scraper.bulk_scrape_to_csv(urls, output_file)
        
    else:
        # Single test
        print(f"\n🎯 Testing intelligent scraping on one pharmacy...")
        test_url = urls[0]  # First URL
        print(f"Test URL: {test_url}")
        
        result = await scraper.scrape_pharmacy_intelligent(test_url, max_pages=10)
        print(f"\n✅ Test Result:")
        print(f"🏥 Pharmacy: {result.get('Name', 'Unknown')}")
        print(f"📍 Location: {result.get('Location', 'N/A')[:100]}...")
        print(f"💊 Treatments: {result.get('Treatments/Therapeutic', 'N/A')[:100]}...")
        return
    
    print(f"\n🎉 Scraping complete!")
    print(f"📁 Results saved to: {result}")
    print(f"📊 Total pharmacies processed: {len(urls)}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n❌ Scraping interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
