# Monday Interrogator

A CLI and Web automation tool to streamline the review of companies listed on a Monday.com board. It fetches company data, filters it by stage, performs web searches, and uses a Large Language Model (LLM) to generate comprehensive investment reviews.

## Features

*   **Monday.com Integration:** Fetches company data directly from your Monday.com board.
*   **Smart Filtering:** Filters items by specific stages (e.g., "Qualified", "Due Diligence").
*   **Web Search Augmentation:** Automatically searches the web (via DuckDuckGo) for recent news and context about the company.
*   **AI-Powered Reviews:** Generates detailed reviews using an LLM (e.g., OpenAI GPT-4o or Gemini).
*   **Intelligent Caching:** Caches reviews locally (SQLite) to save costs and time. Only re-generates reviews if the company data on Monday.com has changed.

## Setup

1.  **Prerequisites:**
    *   Python 3.10+
    *   `uv` package manager (recommended) or `pip`

2.  **Installation:**

    ```bash
    # Clone the repository
    git clone <repository-url>
    cd MondayInterrogator

    # Install dependencies using uv
    uv sync
    # OR with pip
    pip install -r requirements.txt
    ```

3.  **Configuration:**
    Create a `.env` file in the root directory with the following variables:

    ```ini
    # Monday.com Config
    MONDAY_API_KEY=your_monday_api_key
    MONDAY_BOARD_ID=your_board_id

    # Filtering
    MONDAY_QUALIFICATION_STAGE_COLUMN_ID=status_column_id
    MONDAY_QUALIFICATION_STAGE_VALUE="Qualified"

    # LLM Config
    LLM_API_KEY=your_openai_api_key

    # Column Mapping (Logical Name -> Monday Column ID)
    MONDAY_COLUMN_ID_STATUS=status
    MONDAY_COLUMN_ID_LINK=link
    MONDAY_COLUMN_ID_STAGE=status
    MONDAY_COLUMN_ID_TEAM_MEMBER=people
    MONDAY_COLUMN_ID_INVESTMENT=numbers
    MONDAY_COLUMN_ID_TOTAL_RAISE=numbers_1
    MONDAY_COLUMN_ID_INSTRUMENT=text
    ```

## Usage

### CLI

Run the main script:

```bash
python main.py
# OR with uv
uv run main.py
```

The tool will:
1.  Fetch items from the configured Monday board.
2.  Filter for items in the specified stage.
3.  For each item:
    *   Check if a fresh review exists in the local cache.
    *   If not, search the web for the company.
    *   Generate a review using the LLM.
    *   Save the review to the cache.
4.  Display the results in the console.

## Architecture

*   **`src/monday_client.py`**: Handles Monday.com API interactions.
*   **`src/monday_service.py`**: logic for filtering and parsing Monday items.
*   **`src/cache_manager.py`**: Manages caching of reviews using SQLite.
*   **`src/llm_service.py`**: Interface for LLM providers.
*   **`src/search_service.py`**: Handles web searches.
*   **`src/orchestrator.py`**: Coordinates the entire workflow.
