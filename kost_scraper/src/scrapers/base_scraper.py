from abc import ABC, abstractmethod

class BaseScraper(ABC):
    def __init__(self, headless=True):
        self.headless = headless

    @abstractmethod
    async def scrape(self, keyword, max_results=50):
        pass
