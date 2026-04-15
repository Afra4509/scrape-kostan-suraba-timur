import asyncio
from playwright.async_api import async_playwright

async def test_maps_detail():
    url = "https://www.google.com/maps/place/Kost+20+Surabaya+(Putra,+Dekat+Kampus+ITS)/@-7.2831846,112.7845344,15z/data=!4m6!3m5!1s0x2dd7fa687b337c73:0x1b4cb42f0672e81d!8m2!3d-7.2831846!4d112.7845344!16s%2Fg%2F11b6d1_wzy?entry=ttu&g_ep=EgoyMDI0MDQwOC4wIKXMDSoASAFQAw%3D%3D"
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(url)
        await page.wait_for_timeout(5000)
        
        html = await page.content()
        with open("scratch_html.html", "w", encoding="utf-8") as f:
            f.write(html)
            
        await browser.close()

if __name__ == "__main__":
    asyncio.run(test_maps_detail())
