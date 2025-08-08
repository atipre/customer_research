#!/usr/bin/env python3
"""
Test the new HYBRID scraping approach on challenging pharmacy websites
"""

import asyncio
import sys
import os
sys.path.append('src')

from ai_pharmacy_scraper import AIPharmacyScraper

async def test_hybrid_approach():
    """Test hybrid scraping on both easy and difficult sites"""
    
    print("🔄 Testing HYBRID Scraping Approach")
    print("=" * 60)
    
    scraper = AIPharmacyScraper()
    
    # Test sites
    test_sites = [
        "https://fruthpharmacy.com/",      # Problematic JS-heavy site
        "https://www.savewaypharmacy.com/"  # Traditional HTML site
    ]
    
    for i, url in enumerate(test_sites, 1):
        print(f"\n🏥 [{i}/{len(test_sites)}] Testing: {url}")
        print("-" * 50)
        
        try:
            result = await scraper.scrape_pharmacy_hybrid(url, max_pages=3)
            
            print(f"✅ Success! Extracted data:")
            print(f"   Name: {result.get('Name', 'N/A')}")
            print(f"   Locations: {result.get('Number of locations', 'N/A')}")
            print(f"   Address: {result.get('Location', 'N/A')[:100]}...")
            print(f"   Services: {result.get('Services Offered', 'N/A')[:100]}...")
            
        except Exception as e:
            print(f"❌ Failed: {e}")
    
    # Test bulk hybrid
    print(f"\n🚀 Testing HYBRID bulk scrape...")
    output_file = await scraper.bulk_scrape_to_csv_hybrid(
        test_sites, 
        "test_hybrid_results.csv", 
        max_pages_per_site=3
    )
    
    print(f"📄 Results saved to: {output_file}")

if __name__ == "__main__":
    asyncio.run(test_hybrid_approach()) 