import asyncio
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
from src.utils.logger import logger
from src.utils.retry_handler import async_random_delay, with_retry
from src.utils.geocoding import extract_coords_from_url
from src.scrapers.base_scraper import BaseScraper
from tkinter import TclError

class GoogleMapsScraper(BaseScraper):
    async def get_details(self, context, url):
        """Deep scrape a single location URL."""
        page = await context.new_page()
        data = {
            "Alamat Lengkap": "",
            "Nomor Telepon": "",
            "Link Website": "",
            "Latitude": None,
            "Longitude": None,
        }
        
        coords = extract_coords_from_url(url)
        data['Latitude'] = coords[0] if coords else None
        data['Longitude'] = coords[1] if coords else None
        
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=45000)
            await page.wait_for_selector('h1', timeout=15000) # Wait until title appears
            await async_random_delay(1, 3) # Let side panel populate JS
            
            html = await page.content()
            soup = BeautifulSoup(html, 'html.parser')
            
            address_btn = soup.find(attrs={"data-item-id": "address"})
            if address_btn and address_btn.text:
                data["Alamat Lengkap"] = address_btn.text.strip()
                
            phone_btn = soup.find(lambda tag: tag.has_attr('data-item-id') and tag['data-item-id'].startswith('phone:tel:'))
            if phone_btn and phone_btn.text:
                data["Nomor Telepon"] = phone_btn.text.strip()
                
            website_btn = soup.find(attrs={"data-item-id": "authority"})
            if website_btn and website_btn.text:
                link = website_btn.get("href", "")
                if not link and website_btn.parent and website_btn.parent.get("href"):
                    link = website_btn.parent.get("href")
                data["Link Website"] = link
                
        except Exception as e:
            logger.debug(f"Failed to extract deep details for {url}: {e}")
        finally:
            await page.close()
            
        return data

    async def scrape(self, keyword, max_results=50, max_concurrent=5):
        results = []
        urls_to_scrape = []
        logger.info(f"Starting Google Maps search for: {keyword}")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            context = await browser.new_context(
                viewport={'width': 1280, 'height': 800},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )
            page = await context.new_page()
            
            # Step 1: Collect URLs
            try:
                search_url = f"https://www.google.com/maps/search/{keyword.replace(' ', '+')}"
                await page.goto(search_url, wait_until="domcontentloaded", timeout=60000)
                
                await page.wait_for_selector('a[href*="place/"]', timeout=30000)
                await async_random_delay(2, 4)
                
                logger.info(f"Scrolling map results to find listings for '{keyword}'...")
                
                prev_count = 0
                retries = 0
                
                while len(urls_to_scrape) < max_results and retries < 4:
                    html = await page.content()
                    soup = BeautifulSoup(html, 'html.parser')
                    listings = soup.find_all('a', href=lambda href: href and "place/" in href)
                    
                    if len(listings) > prev_count:
                        prev_count = len(listings)
                        retries = 0
                    else:
                        retries += 1
                        
                    for a_tag in listings:
                        url = a_tag.get('href', '')
                        name = a_tag.get('aria-label', '')
                        
                        if not name or not url:
                            continue
                            
                        # Avoid duplicate URLs in this session
                        if not any(item['url'] == url for item in urls_to_scrape):
                            urls_to_scrape.append({"name": name, "url": url})
                            
                    if len(urls_to_scrape) >= max_results:
                        urls_to_scrape = urls_to_scrape[:max_results]
                        break
                        
                    # Scroll container
                    await page.evaluate("""
                        const selectors = [
                            'div[role="feed"]',
                            'div.m6QErb.DxyBCb.kA9KIf.dS8AEf.ecceSd'
                        ];
                        for (let sel of selectors) {
                            const feed = document.querySelector(sel);
                            if (feed) {
                                feed.scrollTo(0, feed.scrollHeight);
                                break;
                            }
                        }
                    """)
                    await async_random_delay(1, 3)

                logger.info(f"Found {len(urls_to_scrape)} URLs for '{keyword}'. Starting Deep Scrape...")
            except Exception as e:
                logger.error(f"Error during GMaps URL collection ({keyword}): {str(e)}")
            finally:
                await page.close()
                

            # Step 2: Deep Scrape Concurrently
            semaphore = asyncio.Semaphore(max_concurrent)
            
            async def process_url(item):
                async with semaphore:
                    try:
                        # Deep extracting details
                        details = await with_retry(self.get_details, context, item['url'], max_retries=2)
                        
                        output = {
                            "Nama Kost": item['name'],
                            "Alamat": details["Alamat Lengkap"],
                            "Nomor Telepon": details["Nomor Telepon"],
                            "Harga": "",
                            "Latitude": details["Latitude"],
                            "Longitude": details["Longitude"],
                            "Link Maps": item['url'],
                            "Link Website": details["Link Website"],
                            "Sumber": "Google Maps"
                        }
                        return output
                    except Exception as e:
                        logger.error(f"Deep scrape failed for {item['name']}: {e}")
                        return None
                        
            tasks = [process_url(item) for item in urls_to_scrape]
            scraped_data = await asyncio.gather(*tasks)
            
            for sd in scraped_data:
                if sd:
                    results.append(sd)
                    
            await browser.close()
            
        logger.info(f"Finished deep scraping '{keyword}', got {len(results)} records.")
        return results
