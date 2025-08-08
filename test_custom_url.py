#!/usr/bin/env python3
"""
Interactive Custom URL Scraper
Allows user to input any pharmacy URL and get results in CSV format
"""

import asyncio
import sys
import os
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
    
    return url

def get_domain_name(url):
    """Extract domain name for filename"""
    try:
        parsed = urlparse(url)
        domain = parsed.netloc or parsed.path
        # Remove www. and special chars
        domain = domain.replace('www.', '').replace('.', '_').replace('/', '').replace(':', '')
        return domain[:20]  # Limit length
    except:
        return "pharmacy"

async def test_custom_url():
    """Interactive custom URL scraper"""
    
    print("🧪 CUSTOM URL PHARMACY SCRAPER")
    print("=" * 50)
    print("🧠 Using LOCAL DeepSeek + Intelligent Best-First Crawling")
    print("📄 Max 5 pages per site (enhanced for multi-location detection)")
    print("🏪 Prioritizes: locations, stores, branches, addresses")
    print()
    
    # Get URL from user
    while True:
        url = input("Enter pharmacy URL (or 'quit' to exit): ").strip()
        
        if url.lower() in ['quit', 'exit', 'q']:
            print("👋 Goodbye!")
            return
            
        if not url:
            print("❌ Please enter a valid URL")
            continue
            
        # Normalize the URL
        normalized_url = normalize_url(url)
        if not normalized_url:
            print("❌ Invalid URL format")
            continue
            
        print(f"🎯 Target: {normalized_url}")
        break
    
    # Initialize scraper
    scraper = AIPharmacyScraper()
    
    # Generate filename
    domain = get_domain_name(normalized_url)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"custom_{domain}_{timestamp}.csv"
    
    print(f"📁 Output file: {output_file}")
    print()
    print("🚀 Starting scrape...")
    print("-" * 30)
    
    try:
        # Scrape the URL using intelligent strategy
        start_time = datetime.now()
        
        result = await scraper.scrape_pharmacy_intelligent(normalized_url)
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        # Save to CSV
        csv_file = await scraper.bulk_scrape_to_csv_intelligent([normalized_url], output_file)
        
        print()
        print("✅ SCRAPING COMPLETE!")
        print("=" * 30)
        print(f"⏱️  Duration: {duration:.1f} seconds")
        print(f"🏥 Pharmacy: {result.get('Name', 'Unknown')}")
        print(f"📍 Location: {result.get('Location', 'N/A')}")
        print(f"📞 Phone/People: {result.get('People', 'N/A')}")
        print(f"💊 Treatments: {result.get('Treatments/Therapeutic', 'N/A')[:100]}...")
        print(f"🛍️  Services: {result.get('Services Offered', 'N/A')[:100]}...")
        print()
        print(f"📁 Results saved to: {csv_file}")
        print()
        
        # Ask if they want to scrape another URL
        while True:
            again = input("Scrape another URL? (y/n): ").strip().lower()
            if again in ['y', 'yes']:
                print()
                await test_custom_url()  # Recursive call
                return
            elif again in ['n', 'no']:
                print("👋 Thanks for using the scraper!")
                return
            else:
                print("Please enter 'y' or 'n'")
        
    except Exception as e:
        print(f"❌ Error scraping {normalized_url}: {e}")
        print()
        
        # Ask if they want to try another URL
        retry = input("Try another URL? (y/n): ").strip().lower()
        if retry in ['y', 'yes']:
            await test_custom_url()

if __name__ == "__main__":
    try:
        asyncio.run(test_custom_url())
    except KeyboardInterrupt:
        print("\n👋 Scraping interrupted. Goodbye!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}") 