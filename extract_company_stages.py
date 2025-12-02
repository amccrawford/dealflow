import os
import json
from dotenv import load_dotenv
from src.monday_client import MondayClient

def extract_stages():
    # Load environment variables
    load_dotenv()
    
    board_id = os.getenv("MONDAY_BOARD_ID")
    if not board_id:
        print("Error: MONDAY_BOARD_ID environment variable not set.")
        return

    try:
        client = MondayClient()
        print(f"Fetching items from board {board_id}...")
        
        # Fetch items (adjust limit if necessary, currently default is 50)
        items = client.get_board_items(board_id=board_id, limit=500)
        
        extracted_data = []
        
        for item in items:
            item_name = item.get("name", "Unknown")
            stage_value = None
            
            # Find the 'stage' column value
            for col in item.get("column_values", []):
                if col["id"] == "stage":
                    stage_value = col["text"]
                    break
            
            extracted_data.append({
                "company_name": item_name,
                "stage": stage_value
            })
            
        output_file = "company_stages.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(extracted_data, f, indent=2)
            
        print(f"Successfully extracted {len(extracted_data)} items to {output_file}")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    extract_stages()
