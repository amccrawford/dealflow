import logging
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
from .monday_service import filter_and_extract_items

logger = logging.getLogger(__name__)

class Orchestrator:
    def __init__(self, monday_client, cache_manager, llm_service):
        self.monday_client = monday_client
        self.cache_manager = cache_manager
        self.llm_service = llm_service

    def process_board(self, board_id: str, stage_col_id: str, stage_val: str, column_mapping: Dict[str, str], force_refresh: bool = False) -> List[Dict[str, Any]]:
        """
        Orchestrates the fetching, filtering, reviewing, and saving process.
        Returns the list of processed items (with reviews).
        """
        logger.info(f"Fetching items from Board {board_id}...")
        
        try:
            items = self.monday_client.get_board_items(board_id)
        except Exception as e:
            logger.error(f"Failed to fetch items from Monday.com after retries: {e}")
            return []
            
        logger.info(f"Fetched {len(items)} total items.")

        logger.info(f"Filtering for stage: '{stage_val}'...")
        qualified_items = filter_and_extract_items(
            items, 
            stage_col_id, 
            stage_val, 
            column_mapping
        )

        if not qualified_items:
            logger.info("No matching items found.")
            return []

        results = []
        
        for item in qualified_items:
            item_id = item['item_id']
            item_name = item['item_name']
            logger.info(f"Processing: {item_name} (ID: {item_id})")

            # 1. Check Cache
            cached_review = self.cache_manager.get_cached_review(item_id, item, force_refresh)
            if cached_review:
                logger.info("  -> Found fresh cached review.")
                item['review'] = cached_review['review_text']
                item['source'] = 'cache'
                results.append(item)
                continue

            if not self.llm_service:
                logger.warning("  -> LLM not configured, skipping generation.")
                item['review'] = None
                item['source'] = 'skipped'
                results.append(item)
                continue

            # 2. Generate Review (Web Search handled by LLM tools)
            logger.info("  -> Generating LLM Review with Google Search...")
            review_text = self.llm_service.generate_review(item, search_context=None)
            
            # 3. Save to Cache
            if "Error generating review" not in review_text:
                logger.info("  -> Saving to cache...")
                self.cache_manager.save_cached_review(item_id, item_name, review_text, item)
                item['review'] = review_text
                item['source'] = 'generated'
            else:
                logger.error(f"  -> Failed: {review_text}")
                item['review'] = None
                item['error'] = review_text
                item['source'] = 'error'

            results.append(item)

        return results
