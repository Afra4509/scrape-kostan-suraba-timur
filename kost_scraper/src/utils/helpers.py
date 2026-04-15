import random
import time

def random_delay(min_sec=2, max_sec=5):
    """Adds a random delay to prevent getting blocked."""
    time.sleep(random.uniform(min_sec, max_sec))

def clean_price(price_str):
    """Extracts numeric value from price string."""
    if not price_str:
        return None
    cleaned = ''.join(filter(str.isdigit, price_str))
    return int(cleaned) if cleaned else None
