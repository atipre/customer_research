#!/usr/bin/env python3
"""
Test scraper on specific 5 URLs provided by user
"""

import asyncio
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.ai_pharmacy_scraper import AIPharmacyScraper

async def test_specific_urls():
    """Test scraper on the 5 specific URLs"""
    
    print("🔬 Testing AI Pharmacy Scraper - 5 Specific URLs")
    print("=" * 60)
    
    # Check API key
    if not os.getenv('OPENROUTER_API_KEY'):
        print("❌ OPENROUTER_API_KEY not found")
        print("📋 Setup required:")
        print("1. Get API key from https://openrouter.ai/")
        print("2. Set environment variable: export OPENROUTER_API_KEY=your_key")
        print("3. Or create .env file with: OPENROUTER_API_KEY=your_key")
        return
    
    # Normalize the URLs (add protocol if missing)
    test_urls = [
        "http://savewaypharmacy.com/",
        "http://highcreekpharmacy.com/", 
        "https://bremorx.com",
        "https://guardianpharmacy.net",
        "https://keystonepharm.com"
    ]
    
    print(f"📋 Testing with {len(test_urls)} URLs:")
    for i, url in enumerate(test_urls, 1):
        print(f"  {i}. {url}")
    
    # Initialize scraper
    scraper = AIPharmacyScraper()
    
    # Scrape all URLs
    output_file = await scraper.bulk_scrape_to_csv(test_urls, "test_5_urls_results.csv")
    
    print(f"\n🎉 Complete! Results saved to: {output_file}")
    print("🔍 Check the CSV file for detailed extraction results!")

if __name__ == "__main__":
    asyncio.run(test_specific_urls()) 