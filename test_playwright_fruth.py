#!/usr/bin/env python3
"""
Test Playwright's ability to bypass Cloudflare protection on Fruth Pharmacy
"""

import asyncio
import sys
sys.path.append('src')

from ai_pharmacy_scraper import AIPharmacyScraper

async def test_playwright_vs_cloudflare():
    """Test Playwright against Cloudflare-protected Fruth site"""
    
    print("🎭 Testing Playwright vs Cloudflare Protection")
    print("=" * 60)
    
    scraper = AIPharmacyScraper()
    
    # Test Fruth with Playwright
    fruth_url = "https://fruthpharmacy.com/"
    
    print(f"🛡️ Testing Cloudflare-protected site: {fruth_url}")
    print("This site blocked crawl4ai with 'Verifying you are human' challenge")
    print("-" * 50)
    
    try:
        result = await scraper.scrape_pharmacy_playwright(fruth_url, max_pages=3)
        
        print(f"\n🎯 PLAYWRIGHT RESULTS:")
        print(f"   Name: {result.get('Name', 'N/A')}")
        print(f"   Locations: {result.get('Number of locations', 'N/A')}")
        print(f"   Address: {result.get('Location', 'N/A')[:100]}...")
        print(f"   Services: {result.get('Services Offered', 'N/A')[:100]}...")
        print(f"   Hours: {result.get('Store Hours', 'N/A')}")
        print(f"   People: {result.get('People', 'N/A')[:100]}...")
        
        if result.get('Name', '').strip() and 'failed' not in result.get('Additional Notes', '').lower():
            print(f"\n✅ SUCCESS: Playwright bypassed Cloudflare!")
        else:
            print(f"\n❌ FAILED: Still blocked by Cloudflare")
            
    except Exception as e:
        print(f"❌ ERROR: {e}")

if __name__ == "__main__":
    asyncio.run(test_playwright_vs_cloudflare()) 