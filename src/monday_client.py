import requests
import os
import json
import logging
from typing import List, Dict, Optional, Any
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type, before_sleep_log

logger = logging.getLogger(__name__)

class MondayClient:
    """
    Client for interacting with the Monday.com GraphQL API.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the Monday client.
        
        Args:
            api_key: Monday.com API key. If None, loads from environment variable MONDAY_API_KEY.
        """
        self.api_key = api_key or os.getenv("MONDAY_API_KEY")
        if not self.api_key:
            raise ValueError("Monday API Key is required. Set MONDAY_API_KEY environment variable or pass it to the constructor.")
        
        self.api_url = "https://api.monday.com/v2"
        self.headers = {
            "Authorization": self.api_key,
            "API-Version": "2023-10" 
        }

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(requests.exceptions.RequestException),
        before_sleep=before_sleep_log(logger, logging.WARNING)
    )
    def _query(self, query: str, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Execute a GraphQL query against the Monday.com API.
        
        Args:
            query: The GraphQL query string.
            variables: Optional dictionary of variables for the query.
            
        Returns:
            The 'data' dictionary from the response.
            
        Raises:
            Exception: If the API returns errors.
        """
        payload = {"query": query}
        if variables:
            payload["variables"] = variables
            
        try:
            response = requests.post(self.api_url, json=payload, headers=self.headers, timeout=30)
            response.raise_for_status() # Raises HTTPError for 4xx/5xx
        except requests.exceptions.RequestException as e:
            # This catches connection errors, timeouts, and HTTP errors raised by raise_for_status
            logger.warning(f"Monday API request failed: {e}. Retrying...")
            raise e
            
        response_json = response.json()
        
        if "errors" in response_json:
            # We generally don't retry logical GraphQL errors unless we implement specific checks for rate limits here
            raise Exception(f"Monday API GraphQL Error: {json.dumps(response_json['errors'], indent=2)}")
            
        return response_json.get("data", {})

    def get_board_items(self, board_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Fetch items from a specific board.
        
        Args:
            board_id: The ID of the board to fetch items from.
            limit: Maximum number of items to fetch (default 50).
            
        Returns:
            A list of items with their column values.
        """
        query = """
        query ($boardId: [ID!], $limit: Int) {
          boards(ids: $boardId) {
            name
            items_page(limit: $limit) {
              items {
                id
                name
                updated_at
                column_values {
                  id
                  text
                  value
                  type
                }
              }
            }
          }
        }
        """
        variables = {
            "boardId": [board_id],
            "limit": limit
        }
        
        data = self._query(query, variables)
        
        if not data.get("boards"):
            raise ValueError(f"Board with ID {board_id} not found or inaccessible.")
            
        # Handle the case where boards is empty or structure is unexpected
        try:
             return data["boards"][0]["items_page"]["items"]
        except (IndexError, KeyError):
             return []

    def get_board_columns(self, board_id: str) -> List[Dict[str, Any]]:
        """
        Fetch column definitions for a board to help mapping.
        
        Args:
            board_id: The ID of the board.
            
        Returns:
            List of column definitions.
        """
        query = """
        query ($boardId: [ID!]) {
          boards(ids: $boardId) {
            columns {
              id
              title
              type
              settings_str
            }
          }
        }
        """
        variables = {"boardId": [board_id]}
        
        data = self._query(query, variables)
        
        if not data.get("boards"):
             return []
             
        return data["boards"][0]["columns"]
