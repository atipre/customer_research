#!/usr/bin/env python3
"""
Debug script to see what content we're actually getting from Fruth Pharmacy pages
"""

import asyncio
import sys
sys.path.append('src')
from crawl4ai import AsyncWebCrawler

async def debug_fruth_content():
    """Check what content we're actually extracting from Fruth pages"""
    
    print("🔍 DEBUGGING: Fruth Pharmacy Content Extraction")
    print("=" * 60)
    
    # Test specific Fruth pages
    pages_to_test = [
        "https://fruthpharmacy.com/",
        "https://fruthpharmacy.com/about",
        "https://fruthpharmacy.com/locations",
        "https://fruthpharmacy.com/services"
    ]
    
    async with AsyncWebCrawler(verbose=True) as crawler:
        for i, url in enumerate(pages_to_test, 1):
            print(f"\n📄 [{i}/{len(pages_to_test)}] Testing: {url}")
            print("-" * 50)
            
            try:
                result = await crawler.arun(
                    url=url,
                    bypass_cache=True,
                    word_count_threshold=10  # Lower threshold to see minimal content
                )
                
                if result.success and result.markdown:
                    content = result.markdown.strip()
                    print(f"✅ SUCCESS - Content length: {len(content)} chars")
                    print(f"📝 First 300 chars:")
                    print(content[:300])
                    print(f"\n📝 Last 300 chars:")
                    print(content[-300:] if len(content) > 300 else content)
                    
                    # Look for key pharmacy info
                    key_terms = ['pharmacy', 'location', 'address', 'phone', 'hour', 'service', 'compounding']
                    found_terms = [term for term in key_terms if term.lower() in content.lower()]
                    print(f"🔍 Found key terms: {found_terms}")
                    
                else:
                    print(f"❌ FAILED - No content extracted")
                    print(f"   Success: {result.success}")
                    print(f"   Markdown length: {len(result.markdown) if result.markdown else 0}")
                    
            except Exception as e:
                print(f"❌ ERROR: {e}")

if __name__ == "__main__":
    asyncio.run(debug_fruth_content()) 