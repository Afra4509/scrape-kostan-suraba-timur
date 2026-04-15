import random
import asyncio
from src.utils.logger import logger

async def async_random_delay(min_sec=2, max_sec=5):
    """Adds a random delay asynchronously to prevent getting blocked."""
    await asyncio.sleep(random.uniform(min_sec, max_sec))

async def with_retry(coroutine_func, *args, max_retries=3, delay=2, **kwargs):
    """Executes a coroutine with retry mechanism."""
    for attempt in range(1, max_retries + 1):
        try:
            return await coroutine_func(*args, **kwargs)
        except Exception as e:
            logger.warning(f"Attempt {attempt}/{max_retries} failed: {str(e)}")
            if attempt == max_retries:
                logger.error(f"Function {coroutine_func.__name__} failed after {max_retries} retries.")
                raise e
            await async_random_delay(delay, delay + 2)
