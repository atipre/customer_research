#!/usr/bin/env python3
"""
AI-Powered Pharmacy Scraper using Multiple Strategies + DeepSeek R1

This module provides comprehensive web scraping capabilities for pharmacy websites,
combining multiple scraping strategies with AI-powered data extraction.

Features:
- Multiple scraping strategies (Comprehensive, Intelligent, Hybrid, Playwright)
- AI-powered data extraction using local DeepSeek R1 model
- Multi-location pharmacy detection and counting
- Standardized CSV output format
- Cloudflare and cookie consent handling
- Robust error handling and fallback mechanisms

Classes:
    AIPharmacyScraper: Main scraper class with multiple strategies

Dependencies:
    - crawl4ai: Web crawling framework
    - playwright: Browser automation (optional)
    - openai: API client for local AI model
    - asyncio: Asynchronous programming support

Example:
    Basic usage:
    
    >>> from ai_pharmacy_scraper import AIPharmacyScraper
    >>> scraper = AIPharmacyScraper()
    >>> result = await scraper.scrape_pharmacy_playwright("https://example-pharmacy.com")
    >>> print(result['Name'], result['Number of locations'])
    
    Bulk processing:
    
    >>> urls = ["https://pharmacy1.com", "https://pharmacy2.com"]
    >>> csv_file = await scraper.bulk_scrape_to_csv_intelligent(urls, "results.csv")

Author: AI Assistant
Date: January 2025
Version: 2.0
"""

import asyncio
import os
import json
import csv
from typing import Dict, Any, List
from datetime import datetime
import logging
from crawl4ai import AsyncWebCrawler
import openai

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AIPharmacyScraper:
    """
    AI-powered pharmacy scraper with multiple strategies and local AI processing.
    
    This class provides four different scraping strategies to handle various types
    of pharmacy websites, from simple HTML sites to complex JavaScript applications.
    
    Strategies:
        1. Comprehensive: Manual URL patterns + sitemap fallback
        2. Intelligent: AI-guided page discovery with keyword weighting  
        3. Hybrid: Intelligent first, manual fallback
        4. Playwright: Full browser automation with JavaScript support
    
    The scraped content is processed by a local DeepSeek R1 model to extract
    structured pharmacy data including locations, services, and contact information.
    
    Attributes:
        client (openai.OpenAI): API client for local AI model communication
        extraction_prompt (str): Template for AI data extraction
        
    Example:
        >>> scraper = AIPharmacyScraper()
        >>> # For protected/dynamic sites
        >>> result = await scraper.scrape_pharmacy_playwright("https://example.com")
        >>> # For bulk processing  
        >>> csv_file = await scraper.bulk_scrape_to_csv_intelligent(urls, "output.csv")
    """
    
    def __init__(self):
        # Configure for LOCAL DeepSeek R1 via llama.cpp server
        self.client = openai.OpenAI(
            api_key="not-needed-for-local",  # Local server doesn't need API key
            base_url="http://localhost:8080/v1"  # Local llama.cpp server
        )
        
        # Extraction prompt matching exact CSV columns
        self.extraction_prompt = """
        You are a pharmacy data extraction expert. Your job is to gather as much informartion about a particular pharmacy as possible. Analyze ALL the provided webpage content from this pharmacy website and extract information for these EXACT fields:

        REQUIRED JSON STRUCTURE:
        {
            "Name": "Clean pharmacy name (no extra text)",
            "Website": "Main website URL", 
            "Number of locations": "Number as string (e.g. '1', '3', '15')",
            "Location": "Complete address(es) - be specific with street, city, state, ZIP, and a newline between each address",
            "Store": "Type of pharmacy (e.g. 'Community pharmacy', 'Compounding pharmacy', 'Specialty pharmacy')", 
            "Store Hours": "Operating hours (clean format like 'Mon-Fri: 9AM-6PM, Sat: 9AM-2PM')",
            "Treatments/Therapeutic": "DETAILED medical specialties/conditions - be VERY specific about conditions treated, medications compounded, and therapeutic areas. For example: 'Human: Sterile compounding for ophthalmic (serum tears, eye drops), bioidentical hormone replacement (testosterone, estrogen, progesterone), pain management (topical creams, neuropathic pain). Veterinary: cardiology medications, diabetes management, seizure treatments, urinary incontinence, kidney disease, dermatology compounds'",
            "Services Offered": "List of services they provide, be detailed about the services they offer, and who they offer them to, also include if they ship medications and specificy the states they ship to (if possible, if you cannot find this information, just they ship but not sure which states)",
            "States": "States they serve/ship to",
            "Additional Notes": "Key highlights like accreditations, years established, special features",
            "People": "Key staff names (pharmacists, owners, directors), and their contact information (email, phone number, etc.) if available"
        }

        EXTRACTION RULES:
        1. Return ONLY valid JSON - no extra text or markdown
        2. Keep each field under 500 characters
        3. If info not found, use empty string ""
        4. Be factual and specific
        5. Clean up any HTML artifacts or messy text
        6. Focus on business-relevant information
        7. For "Store Hours" - format cleanly, not raw HTML
        8. For "Location" - include full addresses when available
        """
    
    async def scrape_pharmacy_comprehensive(self, website_url: str) -> Dict[str, Any]:
        """
        Comprehensive scraping strategy using manual URL patterns and sitemap fallback.
        
        This method systematically tries common pharmacy page URLs (/about, /services, 
        /locations, etc.) and combines the content. If insufficient content is found,
        it falls back to sitemap crawling for broader coverage.
        
        Best for: Traditional HTML websites, established pharmacy chains
        Speed: Medium (5-10 seconds)
        Reliability: High for standard websites
        
        Args:
            website_url (str): Main pharmacy website URL (e.g., "https://example-pharmacy.com")
            
        Returns:
            Dict[str, Any]: Structured pharmacy data with standard fields:
                - Name: Pharmacy name
                - Website: Full URL
                - Number of locations: Count of locations
                - Location: Address(es) separated by " | "
                - Store: Store type (e.g., "Compounding Pharmacy")
                - Store Hours: Operating hours
                - Treatments/Therapeutic: Medical specialties
                - Services Offered: Available services
                - States: States where they operate
                - Additional Notes: Extra information
                - People: Staff info or phone number
                
        Raises:
            Exception: Network errors, parsing failures (returns empty data structure)
            
        Example:
            >>> scraper = AIPharmacyScraper()
            >>> result = await scraper.scrape_pharmacy_comprehensive("https://savewaypharmacy.com")
            >>> print(f"Found {result['Number of locations']} locations")
        """
        logger.info(f"🔍 Starting comprehensive scrape of {website_url}")
        
        try:
            async with AsyncWebCrawler(verbose=True) as crawler:
                
                # First, try to get sitemap and crawl key pages
                logger.info("📄 Crawling sitemap and key pages...")
                
                # Crawl multiple key pages for comprehensive data
                pages_to_crawl = [
                    website_url,  # Homepage
                    f"{website_url}/about",
                    f"{website_url}/services", 
                    f"{website_url}/locations",
                    f"{website_url}/contact",
                    f"{website_url}/staff",
                    f"{website_url}/hours"
                ]
                
                all_content = []
                
                for page_url in pages_to_crawl:
                    try:
                        result = await crawler.arun(
                            url=page_url,
                            bypass_cache=True,
                            word_count_threshold=50,
                            timeout=30000  # Increased crawler timeout to 30 seconds
                        )
                        
                        if result.success and result.markdown:
                            logger.info(f"✅ Scraped: {page_url}")
                            all_content.append(f"=== {page_url} ===\n{result.markdown}\n")
                        else:
                            logger.info(f"⚠️ Skipped: {page_url}")
                            
                    except Exception as e:
                        logger.warning(f"Failed to crawl {page_url}: {e}")
                        continue
                
                # If we didn't get much content, try sitemap crawling
                if len(all_content) < 2:
                    logger.info("🗺️ Trying sitemap crawling...")
                    try:
                        sitemap_result = await crawler.arun(
                            url=website_url,
                            bypass_cache=True,
                            crawl_sitemap=True,
                            timeout=30000
                        )
                        
                        if sitemap_result.success:
                            all_content = [sitemap_result.markdown]
                            logger.info("✅ Sitemap crawl successful")
                    except Exception as e:
                        logger.warning(f"Sitemap crawl failed: {e}")
                
                # Combine all content
                combined_content = "\n".join(all_content)
                
                if not combined_content.strip():
                    logger.error(f"No content extracted from {website_url}")
                    return self._empty_pharmacy_data(website_url)
                
                # Extract with AI
                logger.info("🤖 Extracting structured data with AI...")
                pharmacy_data = await self._extract_with_ai(website_url, combined_content)
                
                return pharmacy_data
                
        except Exception as e:
            logger.error(f"Comprehensive scraping failed for {website_url}: {e}")
            return self._empty_pharmacy_data(website_url)
    
    async def scrape_pharmacy_intelligent(self, website_url: str, max_pages: int = 5) -> Dict[str, Any]:
        """
        Intelligent scraping strategy using AI-guided page discovery.
        
        Uses crawl4ai's best-first crawling with pharmacy-specific keyword weighting
        to automatically discover and prioritize the most relevant pages. Faster than
        comprehensive approach but may miss content on JavaScript-heavy sites.
        
        Best for: Standard pharmacy websites with good internal linking
        Speed: Fast (3-7 seconds)
        Reliability: Medium (fails on JS-heavy or protected sites)
        
        Args:
            website_url (str): Main pharmacy website URL
            max_pages (int, optional): Maximum pages to crawl. Defaults to 5.
            
        Returns:
            Dict[str, Any]: Structured pharmacy data (same format as comprehensive)
            
        Note:
            Falls back to comprehensive strategy if intelligent crawling fails
            
        Example:
            >>> result = await scraper.scrape_pharmacy_intelligent("https://example.com", max_pages=8)
        """
        logger.info(f"🧠 Starting INTELLIGENT scrape of {website_url} (max {max_pages} pages)")
        
        try:
            async with AsyncWebCrawler(verbose=True) as crawler:
                # Use best-first crawling strategy with pharmacy-specific keywords
                result = await crawler.arun(
                    url=website_url,
                    crawl_strategy="best_first",  # Intelligent crawling
                    max_depth=3,                  # Don't go too deep
                    max_pages=max_pages,          # Limit to most important pages - 5 for multi-locations
                    bypass_cache=True,
                    word_count_threshold=50,
                    timeout=45000,  # 45 seconds per page
                    exclude_patterns=[
                        "*/wp-admin/*", "*/admin/*", "*/login/*", 
                        "*/cart/*", "*/checkout/*", "*/search/*",
                        "*.pdf", "*.jpg", "*.png", "*.zip", "*.docx", 
                        "*.doc", "*.blog", "*.blogs"
                    ],
                    # Prioritize pharmacy information pages - ENHANCED for multi-locations
                    keyword_weights={
                        # Location-related keywords (HIGH priority for multi-location detection)
                        "locations": 0.9,
                        "stores": 0.9,
                        "branches": 0.9,
                        "find us": 0.8,
                        "store locator": 0.8,
                        "our locations": 0.8,
                        "multiple locations": 0.8,
                        "store locations": 0.8,
                        "pharmacy locations": 0.8,
                        "address": 0.7,
                        "directions": 0.7,
                        
                        # Core pharmacy info
                        "about": 0.7,
                        "services": 0.7,
                        "contact": 0.7,
                        "about us": 0.7,
                        "staff": 0.7,
                        "team": 0.7,
                        "our-team": 0.7,
                        "hours": 0.7,
                        "people": 0.7,
                        "pharmacy": 0.6,
                        "compounding": 0.6,
                        "prescription": 0.5,
                        "medicine": 0.5
                    }
                )
                
                if result.success and result.markdown:
                    logger.info(f"✅ Intelligent crawl successful - extracted content from multiple key pages")
                    combined_content = result.markdown
                else:
                    logger.warning("⚠️ Intelligent crawl failed, falling back to basic scrape")
                    return await self.scrape_pharmacy_comprehensive(website_url)
                
                # Extract with AI
                logger.info("🤖 Extracting structured data with AI...")
                pharmacy_data = await self._extract_with_ai(website_url, combined_content)
                
                return pharmacy_data
                
        except Exception as e:
            logger.error(f"Intelligent scraping failed for {website_url}: {e}")
            return self._empty_pharmacy_data(website_url)
    
    async def scrape_pharmacy_hybrid(self, website_url: str, max_pages: int = 5) -> Dict[str, Any]:
        """Hybrid approach: Try intelligent crawling first, then fallback to manual URL patterns"""
        logger.info(f"🔄 Starting HYBRID scrape of {website_url} (max {max_pages} pages)")
        
        try:
            async with AsyncWebCrawler(verbose=True) as crawler:
                # First try intelligent crawling
                logger.info("🧠 Trying intelligent crawling...")
                result = await crawler.arun(
                    url=website_url,
                    crawl_strategy="best_first",
                    max_depth=3,
                    max_pages=max_pages,
                    bypass_cache=True,
                    word_count_threshold=50,
                    timeout=45000,
                    exclude_patterns=[
                        "*/wp-admin/*", "*/admin/*", "*/login/*", 
                        "*/cart/*", "*/checkout/*", "*/search/*",
                        "*.pdf", "*.jpg", "*.png", "*.zip", "*.docx", 
                        "*.doc", "*.blog", "*.blogs"
                    ],
                    keyword_weights={
                        "locations": 0.9, "stores": 0.9, "branches": 0.9,
                        "find us": 0.8, "store locator": 0.8, "our locations": 0.8,
                        "about": 0.7, "services": 0.7, "contact": 0.7, 
                        "staff": 0.7, "team": 0.7, "hours": 0.7
                    }
                )
                
                # Check if intelligent crawling found multiple pages
                if result.success and result.markdown and len(result.markdown) > 2000:
                    logger.info("✅ Intelligent crawling successful - found substantial content")
                    combined_content = result.markdown
                else:
                    logger.info("⚠️ Intelligent crawling failed or found minimal content, falling back to manual URLs...")
                    
                    # Fallback to manual URL patterns
                    manual_urls = [
                        website_url,  # Homepage
                        f"{website_url.rstrip('/')}/about",
                        f"{website_url.rstrip('/')}/about-us", 
                        f"{website_url.rstrip('/')}/services",
                        f"{website_url.rstrip('/')}/locations",
                        f"{website_url.rstrip('/')}/location",
                        f"{website_url.rstrip('/')}/contact",
                        f"{website_url.rstrip('/')}/contact-us",
                        f"{website_url.rstrip('/')}/staff",
                        f"{website_url.rstrip('/')}/team",
                        f"{website_url.rstrip('/')}/hours"
                    ]
                    
                    all_content = []
                    for url in manual_urls:
                        try:
                            page_result = await crawler.arun(
                                url=url,
                                bypass_cache=True,
                                word_count_threshold=50,
                                timeout=30000
                            )
                            
                            if page_result.success and page_result.markdown:
                                logger.info(f"✅ Manual crawl success: {url}")
                                all_content.append(f"=== {url} ===\n{page_result.markdown}\n")
                            else:
                                logger.info(f"⚠️ Manual crawl skip: {url}")
                                
                        except Exception as e:
                            logger.warning(f"Manual crawl failed {url}: {e}")
                            continue
                    
                    combined_content = "\n".join(all_content)
                
                if not combined_content.strip():
                    logger.error(f"No content extracted from {website_url}")
                    return self._empty_pharmacy_data(website_url)
                
                # Extract with AI
                logger.info("🤖 Extracting structured data with AI...")
                pharmacy_data = await self._extract_with_ai(website_url, combined_content)
                
                return pharmacy_data
                
        except Exception as e:
            logger.error(f"Hybrid scraping failed for {website_url}: {e}")
            return self._empty_pharmacy_data(website_url)
    
    async def scrape_pharmacy_playwright(self, website_url: str, max_pages: int = 10) -> Dict[str, Any]:
        """
        Advanced scraping strategy using full browser automation.
        
        Uses Playwright to load pages with JavaScript execution, handle cookie consents,
        and bypass basic protections. Most reliable for modern pharmacy websites but
        slower due to full browser rendering.
        
        Features:
        - JavaScript execution for dynamic content
        - Cookie consent banner handling
        - Cloudflare bypass capabilities
        - Comprehensive page pattern testing
        
        Best for: JavaScript-heavy sites, protected sites, modern pharmacy chains
        Speed: Slow (10-30 seconds)
        Reliability: High for most sites
        
        Args:
            website_url (str): Main pharmacy website URL
            max_pages (int, optional): Maximum successful pages to extract. Defaults to 10.
            
        Returns:
            Dict[str, Any]: Structured pharmacy data with enhanced location detection
            
        Raises:
            ImportError: If Playwright is not installed
            Exception: Browser launch failures, network timeouts
            
        Example:
            >>> # Best for protected or dynamic sites
            >>> result = await scraper.scrape_pharmacy_playwright("https://protected-pharmacy.com")
            >>> print(f"Extracted from {result.get('extraction_pages', 0)} pages")
        """
        logger.info(f"🎭 Starting PLAYWRIGHT scrape of {website_url} (trying all page patterns)")
        
        try:
            from playwright.async_api import async_playwright
        except ImportError:
            logger.error("Playwright not installed. Run: pip install playwright && python -m playwright install chromium")
            return self._empty_pharmacy_data(website_url)
        
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(
                    headless=True,
                    args=['--no-sandbox', '--disable-blink-features=AutomationControlled']
                )
                page = await browser.new_page()
                
                # Set realistic headers to avoid detection
                await page.set_extra_http_headers({
                    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
                })
                
                all_content = []
                
                # Try common pharmacy page patterns
                page_patterns = [
                    "",  # Homepage
                    "/about", "/about-us",
                    "/services", "/our-services", 
                    "/locations", "/location", "/stores",
                    "/contact", "/contact-us",
                    "/staff", "/team", "/our-team",
                    "/hours", "/store-hours"
                ]
                
                pages_scraped = 0
                for pattern in page_patterns:
                    # Try all page patterns to get comprehensive coverage
                    url = f"{website_url.rstrip('/')}{pattern}"
                    
                    try:
                        logger.info(f"🌐 Playwright trying: {url}")
                        await page.goto(url, timeout=30000, wait_until='networkidle')
                        
                        # Wait for potential Cloudflare challenge to resolve
                        await page.wait_for_timeout(3000)
                        
                        # Check if we got past Cloudflare
                        content = await page.content()
                        if 'cloudflare' in content.lower() and 'verifying you are human' in content.lower():
                            logger.warning(f"⚠️ Cloudflare challenge detected on {url}")
                            # Try waiting longer for challenge to resolve
                            await page.wait_for_timeout(5000)
                            content = await page.content()
                        
                        # Extract text content
                        text_content = await page.evaluate("""
                            () => {
                                // Remove script and style elements
                                const scripts = document.querySelectorAll('script, style, noscript');
                                scripts.forEach(el => el.remove());
                                
                                // Get clean text content
                                return document.body ? document.body.innerText : document.documentElement.innerText;
                            }
                        """)
                        
                        if text_content and len(text_content.strip()) > 100:
                            logger.info(f"✅ Playwright success: {url} ({len(text_content)} chars)")
                            all_content.append(f"=== {url} ===\n{text_content}\n")
                            pages_scraped += 1
                        else:
                            logger.info(f"⚠️ Playwright skip: {url} (minimal content)")
                            
                    except Exception as e:
                        logger.warning(f"Playwright failed {url}: {e}")
                        continue
                
                await browser.close()
                
                logger.info(f"📊 Playwright completed: {pages_scraped} pages scraped from {len(page_patterns)} patterns tried")
                combined_content = "\n".join(all_content)
                
                # Debug: Check location content
                if '/locations' in combined_content or '/location' in combined_content:
                    logger.info(f"🔍 DEBUG: Found location content in scraped data")
                
                if not combined_content.strip():
                    logger.error(f"No content extracted from {website_url} with Playwright")
                    return self._empty_pharmacy_data(website_url)
                
                # Extract with AI
                logger.info("🤖 Extracting structured data with AI...")
                pharmacy_data = await self._extract_with_ai(website_url, combined_content)
                
                return pharmacy_data
                
        except Exception as e:
            logger.error(f"Playwright scraping failed for {website_url}: {e}")
            return self._empty_pharmacy_data(website_url)
    
    async def _count_locations_only(self, location_content: str) -> str:
        """Focused location counting from location pages only"""
        
        # Truncate location content if too long
        if len(location_content) > 5000:
            location_content = location_content[:5000]
        
        count_prompt = f"""Count the exact number of pharmacy locations/stores/branches in this content. Return ONLY a number (like "1", "26", "56", etc.).

Count each unique STREET ADDRESS as one location. Return ONLY the number (like "1", "26", "56").

Content:
{location_content}

How many different street addresses do you see?"""
        
        try:
            response = await asyncio.to_thread(
                self.client.chat.completions.create,
                model="deepseek",
                messages=[
                    {"role": "system", "content": "Return only a number. Nothing else."},
                    {"role": "user", "content": count_prompt}
                ],
                temperature=0.0,
                max_tokens=10,
                timeout=30
            )
            
            count_text = response.choices[0].message.content.strip()
            
            # Extract just the number
            import re
            number_match = re.search(r'\d+', count_text)
            if number_match:
                return number_match.group(0)
            else:
                return "1"
                
        except Exception as e:
            logger.warning(f"Location counting failed: {e}")
            return "1"
    
    async def _extract_with_ai(self, website_url: str, content: str) -> Dict[str, Any]:
        """Extract structured data using AI with retry logic"""
        
        # Truncate content more aggressively for local model, prioritize location content
        if len(content) > 8000:
            # Try to keep location-specific content
            location_sections = []
            content_parts = content.split("=== ")
            
            for part in content_parts:
                if any(keyword in part.lower() for keyword in ['/locations', '/location', '/stores', 'address', 'location']):
                    location_sections.append(part[:2000])  # Keep first 2000 chars of location pages
            
            # Combine with homepage content
            homepage_content = content_parts[0][:2000] if content_parts else ""
            
            if location_sections:
                content = homepage_content + "\n...[TRUNCATED]...\n" + "\n".join(location_sections)
            else:
                content = content[:4000] + "\n...[TRUNCATED]...\n" + content[-4000:]
            
            # Final length check
            if len(content) > 10000:
                content = content[:8000] + "\n...[FINAL TRUNCATION]..."
        
        # Enhanced prompt for multi-location detection
        simple_prompt = """You MUST return ONLY a valid JSON object. No markdown, no explanations, no other text. Just pure JSON starting with { and ending with }. Extract pharmacy data as JSON with these exact fields:
{"Name": "", "Website": "", "Number of locations": "", "Location": "", "Store": "", "Store Hours": "", "Treatments/Therapeutic": "", "Services Offered": "", "States": "", "Additional Notes": "", "People": ""}

FIELD INSTRUCTIONS:
- Name: Clean pharmacy name only
- Website: Full URL
- Number of locations: **CRITICAL TASK** Count EVERY SINGLE location, store, branch, or address mentioned ANYWHERE in the content. Look for patterns like: Lists of addresses (each address = 1 location), "Store #1", "Store #2", etc., Multiple phone numbers (often indicates multiple locations), Multiple cities/states mentioned, "Locations in:" followed by city lists, Store locator pages with address lists. COUNT THEM ALL. If you see 50+ addresses, return the exact count. If content mentions "56 locations" explicitly, use that number.
- Location: FOR MULTI-LOCATION: List ALL addresses separated by " | ". FOR SINGLE: Full address with city, state, zip
- Store: Store type (e.g., "Compounding Pharmacy", "Retail Pharmacy")
- Store Hours: Operating hours (e.g., "Mon-Fri 9AM-6PM"). If multiple locations have different hours, include all
- Treatments/Therapeutic: Medical specialties and treatments offered
- Services Offered: Services like compounding, delivery, consultations
- States: ALL states where they operate (look for multiple locations across states)
- Additional Notes: Any other relevant information including multi-location details
- People: Staff names and roles with their contact information (email, phone number, etc.) if available. IF NO STAFF INFO FOUND, return Store Phone Number: ###-###-#### format using the main store phone number to replace the #

CRITICAL: Look carefully for multiple locations, addresses, phone numbers, or mentions of "branches", "stores", "locations". Count them ALL. Many pharmacies have 20, 30, 50+ locations. Scan through ALL the scraped content thoroughly to find every location. If you see a location listing page with dozens of addresses, count each one.

Return clean, concise information. If a field has no data, use empty string "".
"""
        
        # Try local DeepSeek model
        models_to_try = [
            "deepseek",  # Local DeepSeek R1 model
        ]
        
        for model in models_to_try:
            try:
                logger.info(f"🤖 Trying {model}...")
                
                response = await asyncio.to_thread(
                    self.client.chat.completions.create,
                    model=model,
                    messages=[
                        {
                            "role": "system", 
                            "content": "You are a data extraction expert. You MUST return ONLY valid JSON format. No markdown, no explanations, no reasoning. Start with { and end with }."
                        },
                        {
                            "role": "user", 
                            "content": f"{simple_prompt}\n\nWebsite: {website_url}\n\nContent:\n{content}"
                        }
                    ],
                    temperature=0.0,  # More deterministic
                    max_tokens=2000,  # Enough for reasoning + JSON output
                    timeout=60
                )
                
                json_content = response.choices[0].message.content.strip()
                
                # Handle DeepSeek R1 reasoning traces more aggressively
                if '<think>' in json_content:
                    # Extract everything after the last </think>
                    parts = json_content.split('</think>')
                    if len(parts) > 1:
                        json_content = parts[-1].strip()
                    else:
                        # If no closing tag, remove everything including <think>
                        json_content = json_content.split('<think>')[0].strip()
                
                # Clean up any remaining artifacts
                json_content = json_content.replace('```json', '').replace('```', '').strip()
                
                # Find JSON object more aggressively
                if not json_content.startswith('{'):
                    import re
                    # Look for JSON object anywhere in the response
                    json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', json_content, re.DOTALL)
                    if json_match:
                        json_content = json_match.group(0)
                    else:
                        logger.warning(f"No JSON found in response from {model}: {json_content[:200]}...")
                        continue
                
                # Parse JSON
                raw_data = json.loads(json_content)
                
                # Map AI output to standard field names
                field_mapping = {
                    'Number_of_locations': 'Number of locations',
                    'Location_details': 'Location', 
                    'Services_offered': 'Services Offered',
                    'Contact_information': 'People',
                    'Store_hours': 'Store Hours',
                    'Specializations': 'Treatments/Therapeutic',
                    'Cookie_policy': 'Additional Notes',
                    'Privacy_policy': 'Additional Notes',
                    'Terms_of_service': 'Additional Notes'
                }
                
                # Create properly formatted pharmacy_data
                pharmacy_data = {}
                standard_fields = ['Name', 'Website', 'Number of locations', 'Location', 'Store', 
                                 'Store Hours', 'Treatments/Therapeutic', 'Services Offered', 
                                 'States', 'Additional Notes', 'People']
                
                # Fill standard fields
                for field in standard_fields:
                    pharmacy_data[field] = raw_data.get(field, '')
                
                # Map non-standard field names
                for ai_field, standard_field in field_mapping.items():
                    if ai_field in raw_data and raw_data[ai_field]:
                        if standard_field == 'Additional Notes':
                            # Combine multiple fields into Additional Notes
                            if pharmacy_data[standard_field]:
                                pharmacy_data[standard_field] += f"; {raw_data[ai_field]}"
                            else:
                                pharmacy_data[standard_field] = raw_data[ai_field]
                        else:
                            pharmacy_data[standard_field] = raw_data[ai_field]
                
                # Ensure website is set correctly
                pharmacy_data['Website'] = website_url
                
                logger.info(f"✅ AI extraction successful with {model}: {pharmacy_data.get('Name', 'Unknown')}")
                return pharmacy_data
                
            except json.JSONDecodeError as e:
                logger.warning(f"JSON parsing failed with {model}: {e}")
                logger.warning(f"Response was: {json_content[:300]}...")
                continue
                
            except Exception as e:
                logger.warning(f"AI extraction failed with {model}: {e}")
                continue
        
        logger.error("All AI models failed")
        return self._empty_pharmacy_data(website_url)
    
    def _empty_pharmacy_data(self, website_url: str) -> Dict[str, Any]:
        """Return empty data structure matching CSV columns"""
        domain = website_url.replace('https://', '').replace('http://', '').replace('www.', '').split('/')[0]
        
        return {
            'Name': domain.split('.')[0].title() + " Pharmacy",
            'Website': website_url,
            'Number of locations': '',
            'Location': '',
            'Store': '',
            'Store Hours': '',
            'Treatments/Therapeutic': '',
            'Services Offered': '',
            'States': '',
            'Additional Notes': 'Extraction failed',
            'People': ''
        }
    
    async def bulk_scrape_to_csv(self, website_urls: List[str], output_file: str = None) -> str:
        """
        Scrape multiple pharmacy websites and save to CSV
        
        Args:
            website_urls: List of pharmacy website URLs
            output_file: Optional output filename
            
        Returns:
            Path to created CSV file
        """
        if not output_file:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"ai_pharmacy_data_{timestamp}.csv"
        
        results = []
        
        logger.info(f"🚀 Starting bulk scrape of {len(website_urls)} pharmacies...")
        
        for i, url in enumerate(website_urls, 1):
            logger.info(f"\n📋 [{i}/{len(website_urls)}] Processing: {url}")
            
            try:
                pharmacy_data = await self.scrape_pharmacy_comprehensive(url)
                results.append(pharmacy_data)
                
                logger.info(f"✅ Completed: {pharmacy_data.get('Name', 'Unknown')}")
                
                # Longer delay to avoid rate limiting
                await asyncio.sleep(5)
                
            except Exception as e:
                logger.error(f"❌ Failed {url}: {e}")
                results.append(self._empty_pharmacy_data(url))
        
        # Write to CSV with exact column structure
        fieldnames = [
            'Name', 'Website', 'Number of locations', 'Location', 'Store', 
            'Store Hours', 'Treatments/Therapeutic', 'Services Offered', 
            'States', 'Additional Notes', 'People'
        ]
        
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results)
        
        successful = len([r for r in results if r.get('Name', '').strip() and 'failed' not in r.get('Additional Notes', '').lower()])
        
        logger.info(f"\n🎉 Bulk scraping complete!")
        logger.info(f"✅ Successful: {successful}/{len(website_urls)}")
        logger.info(f"📄 Output: {output_file}")
        
        return output_file

    async def bulk_scrape_to_csv_intelligent(self, urls: List[str], output_file: str, max_pages_per_site: int = 5) -> str:
        """Bulk scrape multiple pharmacies using intelligent strategy - much faster!"""
        results = []
        total_urls = len(urls)
        
        logger.info(f"🧠 Starting INTELLIGENT bulk scrape of {total_urls} pharmacies...")
        logger.info(f"📄 Max {max_pages_per_site} pages per site (enhanced for multi-location detection)")
        
        for i, url in enumerate(urls, 1):
            logger.info(f"🏥 [{i}/{total_urls}] Processing: {url}")
            
            try:
                result = await self.scrape_pharmacy_intelligent(url, max_pages_per_site)
                results.append(result)
                logger.info(f"✅ [{i}/{total_urls}] Success: {result.get('Name', 'Unknown')}")
                
            except Exception as e:
                logger.error(f"❌ [{i}/{total_urls}] Failed {url}: {e}")
                results.append(self._empty_pharmacy_data(url))
        
        # Write to CSV  
        fieldnames = [
            'Name', 'Website', 'Number of locations', 'Location', 'Store', 
            'Store Hours', 'Treatments/Therapeutic', 'Services Offered', 
            'States', 'Additional Notes', 'People'
        ]
        
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results)
        
        logger.info(f"📁 INTELLIGENT bulk scrape complete! Results saved to: {output_file}")
        return output_file

    async def bulk_scrape_to_csv_hybrid(self, urls: List[str], output_file: str, max_pages_per_site: int = 5) -> str:
        """Bulk scrape using HYBRID strategy - intelligent first, manual fallback"""
        results = []
        total_urls = len(urls)
        
        logger.info(f"🔄 Starting HYBRID bulk scrape of {total_urls} pharmacies...")
        logger.info(f"📄 Intelligent first, then manual URL patterns as fallback")
        
        for i, url in enumerate(urls, 1):
            logger.info(f"🏥 [{i}/{total_urls}] Processing: {url}")
            
            try:
                result = await self.scrape_pharmacy_hybrid(url, max_pages_per_site)
                results.append(result)
                logger.info(f"✅ [{i}/{total_urls}] Success: {result.get('Name', 'Unknown')}")
                
            except Exception as e:
                logger.error(f"❌ [{i}/{total_urls}] Failed {url}: {e}")
                results.append(self._empty_pharmacy_data(url))
        
        # Write to CSV  
        fieldnames = [
            'Name', 'Website', 'Number of locations', 'Location', 'Store', 
            'Store Hours', 'Treatments/Therapeutic', 'Services Offered', 
            'States', 'Additional Notes', 'People'
        ]
        
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results)
        
        logger.info(f"📁 HYBRID bulk scrape complete! Results saved to: {output_file}")
        return output_file

# Test function
async def test_ai_scraper():
    """Test the AI scraper with a sample pharmacy"""
    
    print("🤖 Testing AI Pharmacy Scraper (Crawl4AI + DeepSeek R1)")
    print("=" * 60)
    
    # Check API key
    if not os.getenv('OPENROUTER_API_KEY'):
        print("❌ OPENROUTER_API_KEY not found")
        print("📋 Setup required:")
        print("1. Get API key from https://openrouter.ai/")
        print("2. Add to .env: OPENROUTER_API_KEY=your_key")
        return
    
    scraper = AIPharmacyScraper()
    
    # Test with one pharmacy
    test_url = "http://savewaypharmacy.com/"
    print(f"\n🔍 Testing comprehensive scrape: {test_url}")
    
    result = await scraper.scrape_pharmacy_comprehensive(test_url)
    
    print(f"\n📋 AI Extraction Results:")
    print("-" * 40)
    for key, value in result.items():
        print(f"{key}: {value}")
    
    # Test bulk scraping
    print(f"\n🚀 Testing bulk scrape with 2 pharmacies...")
    test_urls = [
        "http://savewaypharmacy.com/",
        "http://highcreekpharmacy.com/"
    ]
    
    output_file = await scraper.bulk_scrape_to_csv(test_urls, "test_ai_output.csv")
    print(f"\n📄 Created: {output_file}")

if __name__ == "__main__":
    asyncio.run(test_ai_scraper()) 