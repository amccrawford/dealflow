# Design Document: Monday.com Company Interrogator & Reviewer

## 1. Overview
This application aims to automate the process of reviewing companies listed on a monday.com board. It fetches company data, filters based on the "Stage" column, generates a comprehensive review using a Large Language Model (LLM), and caches these reviews to ensure efficiency and cost-effectiveness in future runs.

## 2. Architecture

The system consists of four main modules:
1.  **Monday Client:** Handles authentication and data retrieval from monday.com via GraphQL.
2.  **Orchestrator:** Manages the workflow: fetching, filtering, checking cache, invoking LLM, and saving results.
3.  **LLM Service:** Interfaces with the AI provider (e.g., OpenAI, Gemini, Anthropic) to generate reviews.
4.  **Storage/Cache:** Persists generated reviews to avoid redundant processing.

### High-Level Data Flow
1.  **User** initiates the process (via CLI or Script).
2.  **Monday Client** fetches all items from the specified Board.
3.  **Orchestrator** filters items based on the "Stage" column configuration.
4.  For each target company:
    *   **Orchestrator** checks **Storage** for an existing valid review.
    *   *If found:* Returns cached review.
    *   *If not found:*
        *   **LLM Service** is called with company details.
        *   Result is saved to **Storage**.
5.  **Orchestrator** outputs the final list of reviews.

## 3. Technology Stack
*   **Language:** Python 3.10+ (Chosen for rich ecosystem in data and AI).
*   **Monday API:** `monday` (Python client) or raw `requests` for GraphQL.
*   **LLM Provider:** OpenAI API (GPT-4o) or Google Gemini API.
*   **Storage:** SQLite (for robust local caching) or simple JSON file.
*   **Environment Management:** `python-dotenv` for API keys.

## 4. Data Models

### Company Input (from Monday)
*   `id` (Monday Item ID)
*   `name` (Company Name)
*   `stage` (Status label)
*   `website` (Link column)
*   `description` (Text column, if available)

### Company Review (Cached Object)
*   `monday_id`: Unique identifier.
*   `company_name`: String.
*   `review_text`: The LLM generated content.
*   `generated_at`: Timestamp (to allow for cache invalidation policies).
*   `hash`: Hash of input data (to detect if monday data changed, triggering a re-review).

## 5. detailed Component Design

### 5.1 Monday Integration
*   **Endpoint:** `https://api.monday.com/v2`
*   **Query:** Fetch boards, columns (to map "Stage" text to IDs), and items.
*   **Configuration:** `MONDAY_API_KEY`, `BOARD_ID`.

### 5.2 Filtering Logic
*   Configurable list of stages to process (e.g., `["Qualified", "In Review"]`).
*   Items not matching these stages are skipped immediately.

### 5.3 LLM Prompt Strategy
*   **System Prompt:** "You are a venture capital analyst. Review the following company based on available information..."
*   **User Input:** "Company: {name}, Website: {url}, Context: {description}"
*   **Web Search:** Allow the LLM agent to scrape the company website and other relevant websites for deeper analysis.

### 5.4 Caching Strategy
*   **Database:** `reviews.db` (SQLite).
*   **Table:** `reviews`
*   **Logic:**
    *   Before calling LLM, `SELECT * FROM reviews WHERE monday_id = ?`.
    *   (Optional Enhancement) Check if the Monday item's `updated_at` is newer than the local `generated_at`.

## 6. User Interface (CLI)
The initial interface will be a Command Line Interface.
At a later date, an alternative version will be created with a lightweight web interface

```bash
# Run the interrogator
python main.py run --stage "Qualified"

# Clear cache for a specific ID
python main.py clear-cache --id 12345
```

## 7. Configuration (`.env`)
```ini
MONDAY_API_KEY=your_monday_key
MONDAY_BOARD_ID=123456789
LLM_API_KEY=your_llm_key
TARGET_STAGES=Qualified,Review
```

## 8. Future Enhancements
*   **Monday Write-back:** Post the generated review back to a "Review" column in Monday.com.
