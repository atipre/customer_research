#!/usr/bin/env python3
"""
Test Playwright scraper with any URL you want
"""

import asyncio
import sys
sys.path.append('src')

from ai_pharmacy_scraper import AIPharmacyScraper

async def test_custom_url():
    """Test Playwright scraper with user-provided URL"""
    
    print("🎭 Custom Playwright Scraper Test")
    print("=" * 50)
    
    # Get URL from user
    if len(sys.argv) > 1:
        test_url = sys.argv[1]
    else:
        test_url = input("Enter the URL to test: ").strip()
    
    if not test_url.startswith('http'):
        test_url = f"https://{test_url}"
    
    print(f"🌐 Testing: {test_url}")
    print("-" * 50)
    
    scraper = AIPharmacyScraper()
    
    try:
        result = await scraper.scrape_pharmacy_playwright(test_url, max_pages=10)
        
        print(f"\n🎯 PLAYWRIGHT RESULTS:")
        print("=" * 50)
        for key, value in result.items():
            if value and str(value).strip():
                print(f"{key}: {str(value)[:150]}{'...' if len(str(value)) > 150 else ''}")
            else:
                print(f"{key}: [EMPTY]")
        
        # Save to CSV
        import csv
        from datetime import datetime
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        domain = test_url.replace('https://', '').replace('http://', '').replace('www.', '').split('/')[0]
        csv_filename = f"playwright_{domain}_{timestamp}.csv"
        
        # Use standard pharmacy CSV fieldnames
        fieldnames = [
            'Name', 'Website', 'Number of locations', 'Location', 'Store', 
            'Store Hours', 'Treatments/Therapeutic', 'Services Offered', 
            'States', 'Additional Notes', 'People'
        ]
        
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerow(result)
        
        # Check if we got meaningful data
        has_data = any(str(result.get(field, '')).strip() for field in ['Name', 'Location', 'Services Offered', 'Store Hours'])
        
        if has_data:
            print(f"\n✅ SUCCESS: Playwright extracted meaningful data!")
        else:
            print(f"\n⚠️ LIMITED: Playwright connected but found minimal content")
        
        print(f"📄 CSV saved: {csv_filename}")
            
    except Exception as e:
        print(f"❌ ERROR: {e}")
    
    print(f"\n💡 Want to compare with crawl4ai? Try: python test_comparison.py {test_url}")

if __name__ == "__main__":
    asyncio.run(test_custom_url())