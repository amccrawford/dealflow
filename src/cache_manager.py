import hashlib
import json
from typing import Dict, Any, Optional

from src.database import ReviewDatabase

class CacheManager:
    def __init__(self, database: ReviewDatabase):
        self.db = database

    def _generate_data_hash(self, data: Dict[str, Any]) -> str:
        """
        Generates a consistent SHA256 hash for the given company data.
        The data dictionary is first converted to a JSON string with sorted keys
        to ensure consistency in hashing.
        
        Args:
            data: A dictionary containing the company data fetched from Monday.com.
                  This should include all relevant fields that define the company's state.
        
        Returns:
            A SHA256 hash string.
        """
        # Ensure consistent order by sorting keys
        json_string = json.dumps(data, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(json_string.encode('utf-8')).hexdigest()

    def get_cached_review(self, monday_id: str, current_company_data: Dict[str, Any], force_refresh: bool = False) -> Optional[Dict[str, Any]]:
        """
        Retrieves a cached review if it's fresh (i.e., company data has not changed).
        
        Args:
            monday_id: The unique ID of the item in Monday.com.
            current_company_data: The most recent company data fetched from Monday.com.
                                  This is used to compare against the cached data's hash.
                                  Expected to be the output of monday_service.filter_and_extract_items
                                  for a single item.
            force_refresh: If True, bypasses the cache and forces a new review generation.
                                  
        Returns:
            A dictionary containing the cached review data if fresh, otherwise None.
        """
        if force_refresh:
            return None

        cached_review = self.db.get_review(monday_id)
        if cached_review:
            current_data_hash = self._generate_data_hash(current_company_data)
            if cached_review.get("input_hash") == current_data_hash:
                return cached_review
            else:
                # Cache stale, data has changed
                return None
        return None

    def save_cached_review(self, monday_id: str, company_name: str, review_text: str, current_company_data: Dict[str, Any]) -> None:
        """
        Saves or updates a review in the cache.
        
        Args:
            monday_id: The unique ID of the item.
            company_name: The name of the company.
            review_text: The generated review content.
            current_company_data: The current company data from Monday.com used to generate the hash.
        """
        data_hash = self._generate_data_hash(current_company_data)
        self.db.save_review(monday_id, company_name, review_text, data_hash)
