import asyncio
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
import urllib.parse

async def test_mamikos():
    url = "https://mamikos.com/kost/kost-surabaya-murah"
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()
        print(f"Going to {url}")
        
        await page.goto(url, wait_until="domcontentloaded")
        await page.wait_for_timeout(5000)
        
        html = await page.content()
        soup = BeautifulSoup(html, 'html.parser')
        
        links = soup.find_all('a')
        print(f"Found {len(links)} total links on page.")
        
        # Check hrefs
        room_links = [l for l in links if l.get('href') and '/room/' in l.get('href')]
        kos_links = [l for l in links if l.get('href') and ('/kos/' in l.get('href'))]
        print(f"Found {len(room_links)} /room/ links.")
        print(f"Found {len(kos_links)} /kos/ links.")
        
        with open("scratch_mami.html", "w", encoding="utf-8") as f:
            f.write(html)
            
        for a in room_links[:5]:
            print("Room:", a.get('href'))
            
        await browser.close()

if __name__ == "__main__":
    asyncio.run(test_mamikos())
