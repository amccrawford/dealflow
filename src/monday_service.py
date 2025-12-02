import json
from typing import List, Dict, Any, Optional

def filter_and_extract_items(
    items: List[Dict[str, Any]],
    stage_column_id: str,
    stage_value: str,
    column_mapping: Dict[str, str]
) -> List[Dict[str, Any]]:
    """
    Filters items based on a specific stage value and extracts specified columns.

    Args:
        items: List of item dictionaries returned from MondayClient.
        stage_column_id: The ID of the column representing the item's stage (filter criteria).
        stage_value: The value (text label) the stage column must match to be included.
        column_mapping: A dictionary mapping logical field names (keys) to Monday column IDs (values).
                        Example: {'website': 'link_column_id', 'investment': 'numbers_column_id'}

    Returns:
        A list of dictionaries. Each dictionary contains:
        - 'item_id': The Monday item ID.
        - 'item_name': The Monday item name (Company Name).
        - ...plus keys from `column_mapping` with their extracted text values.
    """
    qualified_items_data = []
    
    for item in items:
        item_id = item['id']
        item_name = item['name']
        
        # Initialize extracted data with standard fields
        extracted_data = {
            "item_id": item_id,
            "item_name": item_name
        }
        
        # Initialize mapped fields with None
        for logical_name in column_mapping.keys():
            extracted_data[logical_name] = None

        in_qualification_stage = False
        
        # Create a lookup for this item's columns for faster access if needed, 
        # but iterating is fine for typical column counts (20-50).
        # We iterate once to find everything.
        
        for column_value in item.get('column_values', []):
            c_id = column_value.get('id')
            c_text = column_value.get('text')
            c_value = column_value.get('value') # Raw JSON value

            # 1. Check Filter Condition
            if c_id == stage_column_id:
                # Logic to determine the stage value
                actual_stage_value = c_text
                
                if c_value:
                    try:
                        value_json = json.loads(c_value)
                        # For status columns, 'label' is robust.
                        if isinstance(value_json, dict) and 'label' in value_json:
                            actual_stage_value = value_json['label']
                    except json.JSONDecodeError:
                        pass 
                
                if actual_stage_value == stage_value:
                    in_qualification_stage = True

            # 2. Extract Mapped Columns
            # Check if this column ID is in our mapping values
            # Note: Multiple logical names could theoretically map to the same column ID, 
            # so we check all.
            for logical_name, mapped_id in column_mapping.items():
                if c_id == mapped_id:
                    extracted_data[logical_name] = c_text

        if in_qualification_stage:
            qualified_items_data.append(extracted_data)

    return qualified_items_data
