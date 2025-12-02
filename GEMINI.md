# Monday Interrogator Context

## Project Overview
**Monday Interrogator** is a CLI automation tool designed to streamline the review of companies listed on a Monday.com board. It fetches company data, filters it by stage, and uses a Large Language Model (LLM) to generate comprehensive reviews. These reviews are cached locally (SQLite) to optimize costs and performance.

## Core Architecture
The project follows the design outlined in `DESIGN.md`:
1.  **Monday Client:** Fetches/Updates data via Monday.com GraphQL API.
2.  **Orchestrator:** Manages the pipeline (Fetch -> Filter -> Cache Check -> LLM -> Save).
3.  **LLM Service:** Generates reviews (Provider agnostic, likely OpenAI/Gemini).
4.  **Storage:** SQLite database for caching reviews.

## Technology Stack
*   **Language:** Python (Required version defined in `pyproject.toml`, currently set to `>=3.14` - *Note: This may need adjustment to 3.10+ for broader compatibility unless specific 3.14 features are needed*).
*   **Dependency Management:**  `uv` (implied by `pyproject.toml`).
*   **Configuration:** Environment variables via `.env`.

## Project Structure
*   `main.py`: Entry point for the CLI.
*   `DESIGN.md`: Detailed architectural specification.
*   `WORKPLAN.md`: Phased implementation roadmap.
*   `pyproject.toml`: Project metadata and dependencies.

## Operational Guide

### Setup
1.  Ensure Python is installed.
2.  Install dependencies (once defined):
    ```bash
    uv add 
    uv sync
    ```
3.  Configure environment variables in `.env`:
    ```ini
    MONDAY_API_KEY=...
    MONDAY_BOARD_ID=...
    LLM_API_KEY=...
    ```

### Running the App
```bash
python main.py
```

## Development Guidelines
1.  **Phased Approach:** Follow the roadmap in `WORKPLAN.md`.
2.  **Conventions:**
    *   Use `snake_case` for Python variables/functions.
    *   Type hinting is encouraged.
    *   Keep API keys strictly in `.env`.
3.  **Futureproof:**
    *   Develop the programme in a way that can easily implemented for both the CLI and web versions without significant code duplication
4.  **Documentation:** Update `DESIGN.md` if architectural changes occur.
