import asyncio
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
from src.utils.logger import logger
from src.utils.retry_handler import async_random_delay, with_retry
from src.scrapers.base_scraper import BaseScraper
import urllib.parse

class MamikosScraper(BaseScraper):
    async def get_list_by_url(self, context, url, max_results):
        page = await context.new_page()
        results = []
        try:
            # We must use proper User-Agent to avoid immediate block
            await page.goto(url, wait_until="domcontentloaded", timeout=45000)
            await async_random_delay(3, 5)
            
            # Simple scrolling to load lazy-load items
            for _ in range(3):
                await page.evaluate("window.scrollBy(0, document.body.scrollHeight/2)")
                await async_random_delay(2, 3)
                
            html = await page.content()
            soup = BeautifulSoup(html, 'html.parser')
            
            # This relies on standard class names, might need updates if Mamikos redesigns
            # Standard Mamikos card is often a div with class containing 'kos-card' or 'kost-card'
            cards = soup.find_all('div', class_=lambda c: c and ('card' in c.lower() or 'list' in c.lower()))
            
            # For simplicity, extract all anchors with href to /room/
            links = soup.find_all('a', href=lambda h: h and '/room/' in h)
            
            for link in links:
                base_info = {
                    "Link Listing": "https://mamikos.com" + link['href'] if link['href'].startswith('/') else link['href'],
                    "Nama Kost": "",
                    "Harga": "",
                    "Area Lokasi": "",
                    "Nomor Telepon": "" # Mamikos usually requires login to see WA
                }
                
                # Extract text heuristically from children
                texts = [s for s in link.stripped_strings]
                if texts:
                    base_info["Nama Kost"] = texts[0]
                    
                # Look for price
                for t in texts:
                    if 'Rp' in t or 'Bulan' in t or 'Tahun' in t:
                        base_info["Harga"] = t
                        break
                        
                # Look for region
                for i, t in enumerate(texts):
                    if t.lower() in ["putra", "putri", "campur"] and i+1 < len(texts):
                        base_info["Area Lokasi"] = texts[i+1]

                if base_info["Nama Kost"]:
                    # check dup in loop
                    if not any(r["Link Listing"] == base_info["Link Listing"] for r in results):
                        results.append(base_info)
                        
                if len(results) >= max_results:
                    break
                    
        except Exception as e:
            logger.error(f"Failed to scrape Mamikos URL {url}: {e}")
        finally:
            await page.close()
            
        return results

    async def scrape(self, keyword, max_results=50, max_concurrent=1):
        results = []
        logger.info(f"Starting Mamikos search for: {keyword}")
        
        # Mapping keyword to Mamikos Query
        # They use ?q=keyword
        encoded_kw = urllib.parse.quote_plus(keyword)
        search_urls = [
            f"https://mamikos.com/search?q={encoded_kw}"
        ]
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            context = await browser.new_context(
                viewport={'width': 1280, 'height': 800},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36'
            )
            
            # Block resources to speed up
            await context.route("**/*", lambda route: route.abort() if route.request.resource_type in ["image", "media"] else route.continue_())
            
            for url in search_urls:
                data = await with_retry(self.get_list_by_url, context, url, max_results)
                results.extend(data)
                
            await browser.close()
            
        logger.info(f"Found {len(results)} items from Mamikos for '{keyword}'")
        return results
