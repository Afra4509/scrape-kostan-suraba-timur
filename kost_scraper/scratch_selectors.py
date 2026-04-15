import asyncio
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup

async def test_maps_detail():
    url = "https://www.google.com/maps/search/Kost+20+Surabaya+ITS"
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(url)
        await page.wait_for_selector('h1', timeout=10000) # Wait for title
        await page.wait_for_timeout(3000)
        
        html = await page.content()
        soup = BeautifulSoup(html, 'html.parser')
        
        # Try finding address and phone using data-item-id
        address_btn = soup.find(attrs={"data-item-id": "address"})
        phone_btn = soup.find(lambda tag: tag.has_attr('data-item-id') and tag['data-item-id'].startswith('phone:tel:'))
        
        print("Address:", address_btn.text if address_btn else "Not found")
        print("Phone:", phone_btn.text if phone_btn else "Not found")
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(test_maps_detail())
