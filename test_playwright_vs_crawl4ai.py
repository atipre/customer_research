#!/usr/bin/env python3
"""
Test Playwright vs Crawl4AI for pharmacy website navigation discovery
"""

import asyncio
from playwright.async_api import async_playwright
from crawl4ai import AsyncWebCrawler
import re

async def test_playwright_navigation(url: str):
    """Test what Playwright can discover"""
    print(f"🎭 Testing Playwright navigation discovery on {url}")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        
        try:
            await page.goto(url, timeout=30000)
            await page.wait_for_timeout(3000)  # Just wait 3 seconds instead of networkidle
            
            # Get all navigation links
            links = await page.evaluate("""
                () => {
                    const links = Array.from(document.querySelectorAll('a[href]'));
                    return links.map(link => ({
                        text: link.textContent.trim(),
                        href: link.href,
                        visible: window.getComputedStyle(link).display !== 'none'
                    })).filter(link => 
                        link.visible && 
                        link.href.includes(window.location.hostname) &&
                        link.text.length > 0
                    );
                }
            """)
            
            # Look for pharmacy-relevant pages
            relevant_links = []
            keywords = ['about', 'location', 'contact', 'service', 'staff', 'team', 'hour', 'store']
            
            for link in links:
                text_lower = link['text'].lower()
                href_lower = link['href'].lower()
                
                if any(keyword in text_lower or keyword in href_lower for keyword in keywords):
                    relevant_links.append(link)
            
            print(f"📋 Found {len(relevant_links)} relevant navigation links:")
            for link in relevant_links[:10]:  # Show first 10
                print(f"   • {link['text'][:30]} → {link['href']}")
            
            print(f"\n🔍 ALL LINKS (first 10):")
            for link in links[:10]:
                print(f"   • {link['text'][:30]} → {link['href']}")
            
            return relevant_links
            
        finally:
            await browser.close()

async def test_crawl4ai_links(url: str):
    """Test what Crawl4AI can see in static HTML"""
    print(f"\n🕸️  Testing Crawl4AI static HTML discovery on {url}")
    
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(url, bypass_cache=True)
        
        if result.success:
            # Extract links from markdown
            markdown = result.markdown
            link_pattern = r'\[([^\]]+)\]\(([^)]+)\)'
            links = re.findall(link_pattern, markdown)
            
            # Filter for relevant links
            relevant_links = []
            keywords = ['about', 'location', 'contact', 'service', 'staff', 'team', 'hour', 'store']
            
            for text, href in links:
                if any(keyword in text.lower() or keyword in href.lower() for keyword in keywords):
                    relevant_links.append((text, href))
            
            print(f"📋 Found {len(relevant_links)} relevant links in static HTML:")
            for text, href in relevant_links[:10]:
                print(f"   • {text[:30]} → {href}")
            
            return relevant_links
        else:
            print("❌ Crawl4AI failed to get content")
            return []

async def main():
    """Compare both approaches"""
    test_url = "https://www.savewaypharmacy.com/"  # Try a different pharmacy
    
    print("🔍 COMPARISON: Playwright vs Crawl4AI Navigation Discovery")
    print("=" * 70)
    
    # Test Playwright
    playwright_links = await test_playwright_navigation(test_url)
    
    # Test Crawl4AI
    crawl4ai_links = await test_crawl4ai_links(test_url)
    
    print(f"\n📊 RESULTS:")
    print(f"   Playwright found: {len(playwright_links)} relevant links")
    print(f"   Crawl4AI found:   {len(crawl4ai_links)} relevant links")
    print(f"\n💡 Playwright can see {len(playwright_links) - len(crawl4ai_links)} more navigation options!")

if __name__ == "__main__":
    asyncio.run(main()) 