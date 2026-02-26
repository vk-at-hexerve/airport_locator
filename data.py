import json
from pathlib import Path
from typing import List

# In-memory storage for the airports data
airports_data: List[dict] = []

def load_airports_data():
    """Load the JSON dataset into memory."""
    global airports_data
    
    # Path to the dataset (relative to this file, assuming both are in the same folder or project root)
    base_dir = Path(__file__).resolve().parent
    data_path = base_dir / "airport_bases.json"
    
    try:
        if data_path.exists():
            print(f"Loading data from {data_path}...")
            with open(data_path, "r", encoding="utf-8") as f:
                airports_data.extend(json.load(f))
            print(f"Successfully loaded {len(airports_data)} airports.")
        else:
            print(f"Warning: Data file not found at {data_path}")
    except Exception as e:
        print(f"Error loading airports data: {e}")

def get_airports_data() -> List[dict]:
    """Return the in-memory airports data."""
    return airports_data
