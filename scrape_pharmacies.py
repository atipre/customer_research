#!/usr/bin/env python3
"""
Scrape pharmacies from your Potential Clients CSV
Uses AI-powered comprehensive scraping
"""

import asyncio
import sys
import os
import csv
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.ai_pharmacy_scraper import AIPharmacyScraper

async def scrape_from_csv():
    """Scrape all pharmacies from Potential Clients CSV"""
    
    print("🚀 AI Pharmacy Scraper - Potential Clients")
    print("=" * 50)
    
    # Check API key
    if not os.getenv('OPENROUTER_API_KEY'):
        print("❌ OPENROUTER_API_KEY not found in .env")
        print("📋 Setup required:")
        print("1. Get API key from https://openrouter.ai/")
        print("2. Add to .env: OPENROUTER_API_KEY=your_key")
        return
    
    # Read URLs from CSV
    csv_file = "Potential Clients - Sheet1.csv"
    pharmacy_urls = []
    
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                website = row.get('Website', '').strip()
                if website and website.startswith('http'):
                    pharmacy_urls.append(website)
        
        print(f"📋 Found {len(pharmacy_urls)} pharmacy URLs in {csv_file}")
        
        if not pharmacy_urls:
            print("❌ No valid URLs found in CSV")
            return
            
    except FileNotFoundError:
        print(f"❌ {csv_file} not found")
        return
    
    # Initialize scraper
    scraper = AIPharmacyScraper()
    
    # Scrape all pharmacies
    output_file = await scraper.bulk_scrape_to_csv(pharmacy_urls)
    
    print(f"\n🎉 Complete! Clean data saved to: {output_file}")
    print("📊 This file matches your CSV structure exactly")
    print("🔗 Import to Google Sheets or use directly")

if __name__ == "__main__":
    asyncio.run(scrape_from_csv()) 