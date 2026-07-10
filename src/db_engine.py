import sqlite3
import os

class DatabaseEngine:
    def __init__(self, db_path="db/retail_warehouse.db"):
        self.db_path = db_path
        
    def get_connection(self):
        """Creates and returns a thread-safe SQLite connection."""
        if not os.path.exists(self.db_path):
            print(f"[WARNING] Database not found at {self.db_path}. Please run ETL pipeline first.")
        
        # check_same_thread=False is necessary for Streamlit to prevent thread-locking errors
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        return conn

# Create a singleton instance to be imported by other files
engine = DatabaseEngine()