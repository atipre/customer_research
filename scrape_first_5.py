#!/usr/bin/env python3
"""
Scrape first 5 pharmacies from Potential Clients CSV
Test the detailed extraction on a small subset
"""

import asyncio
import sys
import os
import csv
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.ai_pharmacy_scraper import AIPharmacyScraper

async def scrape_first_5():
    """Scrape first 5 pharmacies from CSV for testing"""
    
    print("🔬 Testing AI Pharmacy Scraper - First 5 URLs")
    print("=" * 50)
    
    # Check API key
    if not os.getenv('OPENROUTER_API_KEY'):
        print("❌ OPENROUTER_API_KEY not found in .env")
        return
    
    # Read first 5 URLs from CSV
    csv_file = "Potential Clients - Sheet1.csv"
    pharmacy_urls = []
    
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader):
                if i >= 5:  # Only first 5
                    break
                    
                website = row.get('Website', '').strip()
                name = row.get('Name', '').strip()
                
                if website and website.startswith('http'):
                    pharmacy_urls.append(website)
                    print(f"  {i+1}. {name} - {website}")
        
        print(f"\n📋 Testing with {len(pharmacy_urls)} pharmacies")
        
        if not pharmacy_urls:
            print("❌ No valid URLs found in first 5 rows")
            return
            
    except FileNotFoundError:
        print(f"❌ {csv_file} not found")
        return
    
    # Initialize scraper
    scraper = AIPharmacyScraper()
    
    # Scrape first 5 pharmacies
    output_file = await scraper.bulk_scrape_to_csv(pharmacy_urls, "first_5_detailed_results.csv")
    
    print(f"\n🎉 Complete! Detailed data saved to: {output_file}")
    print("🔍 Check the 'Treatments/Therpauetic' column for detailed results!")

if __name__ == "__main__":
    asyncio.run(scrape_first_5()) 