# Phased Work Plan: Monday.com Company Interrogator

## Phase 1: Foundation & Monday.com Integration (Completed)
**Goal:** Establish project structure and successfully fetch data from Monday.com.

1.  **Project Setup** (Done)
    *   Initialize Python environment (venv).
    *   Create `requirements.txt`.
    *   Setup `.env` configuration handling.
    *   Use uv to manage the environment
2.  **Monday.com Client** (Done)
    *   Implement connection to Monday.com GraphQL API.
    *   Create function to fetch board items and column values.
    *   **Deliverable:** A script that prints raw company data from Monday.com.
3.  **Data Parsing** (Done)
    *   Map complex Monday column structures (e.g., Link, Status) to a clean `Company` data object.
    *   Implement "Stage" filtering logic locally.

## Phase 2: Caching Layer (Completed)
**Goal:** Persist data to avoid redundant API/LLM calls.

1.  **Database Setup** (Done)
    *   Initialize SQLite database (`reviews.db`).
    *   Define schema for `reviews` table (id, monday_id, name, review_text, generated_at, input_hash).
2.  **Cache Logic** (Done)
    *   Implement `get_review(monday_id)` to retrieve existing reviews.
    *   Implement `save_review(monday_id, data, review)` to store new ones.
    *   Implement hashing logic to detect if company data has changed since the last review.

## Phase 3: LLM Integration (Completed)
**Goal:** Generate reviews using an AI provider.

1.  **Service Wrapper** (Done)
    *   Create an abstraction layer for the LLM provider (e.g., `LLMService` class).
    *   Implement connection to OpenAI or Gemini API.
2.  **Prompt Engineering** (Done)
    *   Design the system prompt ("Venture Capital Analyst").
    *   Construct the user prompt using the `Company` object fields.
3.  **Web Search Integration** (Done)
    *   Integrate a search tool (SearchService with DuckDuckGo) to augment the LLM's context with live web data.

## Phase 4: Orchestration & CLI (Completed)
**Goal:** Tie everything together into a usable application.

1.  **Main Logic** (Done)
    *   Combine Fetch -> Filter -> Check Cache -> (LLM + Search) -> Save.
    *   Refactored into `Orchestrator` class for reusability.
2.  **CLI Interface** (Done)
    *   Implement `argparse` or `click` for command-line arguments (Basic implementation in `main.py`).
    *   Add commands: `run` (main process).
    *   Add flags: `--stage` (filter - now handles "0" for null stages), `--force` (ignore cache) (Done).

## Phase 5: Testing & Refinement (In Progress)
**Goal:** Ensure reliability and usability.

1.  **Error Handling** (Partially Done)
    *   Gracefully handle API rate limits and network errors.
2.  **Validation**
    *   Verify the quality of LLM outputs.
    *   Ensure cache invalidation works as expected.
3.  **Documentation**
    *   Update `README.md` with setup and usage instructions.

## Phase 6: Web Interface (Next)
**Goal:** Create a web-based UI reusing the core logic.
