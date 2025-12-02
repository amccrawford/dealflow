import requests
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type, before_sleep_log

logger = logging.getLogger(__name__)

class LLMService:
    def __init__(self, api_key: str, provider: str = "gemini", model: str = "gemini-2.5-flash", timeout: int = 90):
        self.api_key = api_key
        self.provider = provider
        self.model = model
        self.timeout = timeout
        self.api_url = self._get_api_url(provider)

    def _load_system_prompt(self) -> Optional[str]:
        """Loads and and assembles the system prompt with portfolio data."""
        try:
            # Base path is the directory of llm_service.py
            base_path = Path(__file__).parent
            prompt_path = base_path / 'Search_system_prompt.txt'
            portfolio_path = base_path / 'portfolio.json'
            
            if not prompt_path.exists() or not portfolio_path.exists():
                print(f"Error: System prompt or portfolio file not found in {base_path}")
                return None

            prompt_text = prompt_path.read_text(encoding='utf-8')
            portfolio_content = portfolio_path.read_text(encoding='utf-8')
            
            return prompt_text.replace('{portfolio.json}', portfolio_content)
        except Exception as e:
            print(f"Error loading system prompt: {e}")
            return None

    def _get_api_url(self, provider: str) -> str:
        if provider.lower() == "openai":
            return "https://api.openai.com/v1/chat/completions"
        elif provider.lower() == "gemini":
            return f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        # Placeholder for other providers
        return "https://api.openai.com/v1/chat/completions"

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        retry=retry_if_exception_type(requests.exceptions.RequestException),
        before_sleep=before_sleep_log(logger, logging.WARNING)
    )
    def _execute_api_call(self, headers: Dict[str, Any], payload: Dict[str, Any]) -> Dict[str, Any]:
        """Executes the API call with retry logic."""
        response = requests.post(self.api_url, headers=headers, json=payload, timeout=self.timeout)
        response.raise_for_status()
        return response.json()

    def generate_review(self, company_data: Dict[str, Any], search_context: Optional[str] = None) -> str:
        """
        Generates a review for a company based on its data.
        
        Args:
            company_data: Dictionary containing company information.
            search_context: Optional string containing web search results to augment context. (No longer used directly for Gemini with tool)

        Returns:
            The generated review text.
        """
        user_prompt = self._construct_prompt(company_data, search_context)
        
        system_prompt = self._load_system_prompt()
        if not system_prompt:
            return "Error: System prompt could not be loaded."

        try:
            if self.provider.lower() == "gemini":
                headers = {
                    "x-goog-api-key": self.api_key,
                    "Content-Type": "application/json"
                }
                payload = {
                    "contents": [{
                        "role": "user",
                        "parts": [{"text": user_prompt}]
                    }],
                    "tools": [
                        {"googleSearch": {}}
                    ],
                    "system_instruction": {
                        "parts": [{"text": system_prompt}]
                    },
                    "generationConfig": {
                        "temperature": 0.7
                    }
                }
                
                result = self._execute_api_call(headers, payload)
                
                # Gemini response structure
                return result['candidates'][0]['content']['parts'][0]['text']

            else:
                # Default to OpenAI
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }

                payload = {
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "temperature": 0.7
                }

                result = self._execute_api_call(headers, payload)
                return result['choices'][0]['message']['content']

        except requests.exceptions.RequestException as e:
            # Log the error or re-raise specific exceptions as needed
            # For now, we return the error message to handle it upstream
            logger.error(f"LLM API request failed after retries: {e}")
            if hasattr(e, 'response') and e.response is not None:
                return f"Error generating review: {e} - {e.response.text}"
            return f"Error generating review: {e}"
        except (KeyError, IndexError) as e:
             logger.error(f"Error parsing LLM response: {e}")
             return f"Error parsing response: {e}"

    def _construct_prompt(self, company_data: Dict[str, Any], search_context: Optional[str] = None) -> str:
        """
        Constructs a formatted string from the company data.
        """
        prompt = "Please analyze the following company:\n\n"
        
        # specific ordering or formatting could go here
        for key, value in company_data.items():
            formatted_key = key.replace('_', ' ').title()
            prompt += f"**{formatted_key}**: {value}\n"
        
        if search_context:
            prompt += f"\n**Additional Web Search Context**:\n{search_context}\n"
            
        return prompt
