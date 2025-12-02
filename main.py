import os
import sys
import logging
import argparse # Import argparse
from dotenv import load_dotenv

# Add the project root to the python path so we can import src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), ".")))

from src.monday_client import MondayClient
from src.cache_manager import CacheManager
from src.database import ReviewDatabase
from src.llm_service import LLMService
from src.orchestrator import Orchestrator

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(message)s')

def main():
    print("--- Monday Interrogator CLI ---")
    load_dotenv()

    # --- Argument Parsing ---
    parser = argparse.ArgumentParser(description="Monday.com Company Review Interrogator")
    parser.add_argument("--stage", type=str, help="Filter companies by this stage value, overriding MONDAY_QUALIFICATION_STAGE_VALUE.")
    parser.add_argument("--force", action="store_true", help="Force refresh data, bypassing cache validation.")
    args = parser.parse_args()

    # --- Configuration ---
    monday_api_key = os.getenv("MONDAY_API_KEY")
    board_id = os.getenv("MONDAY_BOARD_ID")
    llm_api_key = os.getenv("LLM_API_KEY")
    
    # Filtering Config
    stage_col_id = os.getenv("MONDAY_QUALIFICATION_STAGE_COLUMN_ID")
    
    # Determine stage_val based on command line argument
    if args.stage is not None: # If --stage argument was provided
        if args.stage == "0":
            stage_val = None # "Stage 0" means filter for null/empty stage
        else:
            stage_val = f"Stage {args.stage}" # e.g., "Stage 1", "Stage 2"
    else: # If --stage argument was NOT provided, use environment variable as fallback
        stage_val_env = os.getenv("MONDAY_QUALIFICATION_STAGE_VALUE")
        if stage_val_env == "0":
            stage_val = None
        elif stage_val_env:
            stage_val = f"Stage {stage_val_env}"
        else:
            stage_val = None # Default to filtering for null stages if no stage is specified

    # Data Extraction Config
    col_mapping_config = {
        "status": os.getenv("MONDAY_COLUMN_ID_STATUS"),
        "link": os.getenv("MONDAY_COLUMN_ID_LINK"),
        "stage": os.getenv("MONDAY_COLUMN_ID_STAGE"),
        "team_member": os.getenv("MONDAY_COLUMN_ID_TEAM_MEMBER"),
        "investment": os.getenv("MONDAY_COLUMN_ID_INVESTMENT"),
        "total_raise": os.getenv("MONDAY_COLUMN_ID_TOTAL_RAISE"),
        "instrument": os.getenv("MONDAY_COLUMN_ID_INSTRUMENT")
    }

    # Validate critical config (stage_val can be empty if user explicitly wants to filter for empty stages)
    if not all([monday_api_key, board_id, stage_col_id]):
        print("Error: Missing critical configuration. MONDAY_API_KEY, MONDAY_BOARD_ID, MONDAY_QUALIFICATION_STAGE_COLUMN_ID must be set.")
        return

    if not llm_api_key:
        print("Warning: LLM_API_KEY not set. Reviews will not be generated.")

    # Filter out missing column IDs
    column_mapping = {k: v for k, v in col_mapping_config.items() if v}

    # Initialize Services
    try:
        db = ReviewDatabase()
        cache_manager = CacheManager(db)
        
        provider = os.getenv("LLM_PROVIDER", "gemini")
        model = os.getenv("LLM_MODEL", "gemini-2.5-flash")
        
        llm_service = LLMService(api_key=llm_api_key, provider=provider, model=model) if llm_api_key else None
        client = MondayClient(api_key=monday_api_key)
        
        orchestrator = Orchestrator(client, cache_manager, llm_service)
        
        results = orchestrator.process_board(board_id, stage_col_id, stage_val, column_mapping, force_refresh=args.force)

        if results:
            print("\n--- Processing Complete ---")
            for item in results:
                print(f"Item: {item['item_name']} ({item.get('source', 'unknown')})")
                if item.get('review'):
                     print(f"Review: {item['review'][:100].replace('\n', ' ')}...")
                elif item.get('error'):
                     print(f"Error: {item['error']}")
                print("-" * 20)

    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"An error occurred: {e}")
        # import traceback
        # traceback.print_exc()

if __name__ == "__main__":
    main()
