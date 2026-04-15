import argparse
import asyncio
from src.scrapers.google_maps import GoogleMapsScraper
from src.scrapers.mamikos import MamikosScraper
from src.processors.data_processor import DataProcessor
from src.processors.deduplicator import deduplicate_and_merge
from src.utils.logger import logger
from src.utils.config_loader import config
import time

async def main():
    parser = argparse.ArgumentParser(description="Kost Scraper Production-Level")
    parser.add_argument('--keywords', type=str, help='Comma separated keywords', default=",".join(config['keywords']))
    parser.add_argument('--max-results', type=int, help='Max results per platform', default=config['scraping']['max_maps_results'])
    parser.add_argument('--headless', type=bool, help='Run in headless mode', default=config['scraping']['headless'])
    parser.add_argument('--output', type=str, help='Output file name', default=config['output']['filename'])
    parser.add_argument('--skip-mamikos', action='store_true', help='Skip Mamikos scraping')
    
    args = parser.parse_args()
    
    keywords = [k.strip() for k in args.keywords.split(',')]
    max_res = args.max_results
    
    all_maps_data = []
    all_mamikos_data = []
    
    start_time = time.time()
    logger.info("Initializing Production Kost Scraper...")
    
    # 1. Google Maps Scraping
    gmaps_scraper = GoogleMapsScraper(headless=args.headless)
    for kw in keywords:
        logger.info(f"--- GMAPS: Searching for '{kw}' ---")
        data = await gmaps_scraper.scrape(kw, max_results=max_res, max_concurrent=config['scraping']['max_concurrent_pages'])
        all_maps_data.extend(data)
        
    # 2. Mamikos Scraping
    if not args.skip_mamikos:
        mamikos_scraper = MamikosScraper(headless=args.headless)
        # Mamikos keyword mapping relies on locations. Let's just use original kw
        for kw in keywords:
            if "kos" in kw.lower() or "kost" in kw.lower():
                logger.info(f"--- MAMIKOS: Searching for '{kw}' ---")
                m_data = await mamikos_scraper.scrape(kw, max_results=max_res)
                all_mamikos_data.extend(m_data)
                
    if not all_maps_data and not all_mamikos_data:
        logger.warning("No data retrieved from any source. Exiting.")
        return
        
    # 3. Data Processing and Fusion
    logger.info("Starting Data Fusion and Deduplication...")
    final_data = deduplicate_and_merge(all_maps_data, all_mamikos_data)
    
    processor = DataProcessor(final_data)
    processor.process_and_clean()
    
    # 4. Generate Output and Visualization
    processor.export(args.output)
    
    try:
        processor.generate_map("kost_map_visualization.html")
    except Exception as e:
        logger.error(f"Failed to generate Map Visualization: {e}")
    
    elapsed = time.time() - start_time
    print(f"\n[DONE] Scraping and processing completed in {elapsed:.2f} seconds!")
    print(f"[INFO] Total Data: {len(final_data)} records")
    print(f"[INFO] Output saved to: {config['output']['dir']}/{args.output}")

if __name__ == "__main__":
    asyncio.run(main())
