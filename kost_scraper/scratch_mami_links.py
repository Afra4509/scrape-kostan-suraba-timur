from bs4 import BeautifulSoup
import re

with open("scratch_mami.html", "r", encoding="utf-8") as f:
    html = f.read()
    soup = BeautifulSoup(html, 'html.parser')
    for a in soup.find_all('a'):
        href = a.get('href')
        if href and ('/kos' in href or '/room' in href):
            print("Link:", href, "| Text:", a.text.strip())
