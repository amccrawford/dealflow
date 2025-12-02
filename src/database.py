import sqlite3
import logging
from datetime import datetime
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class ReviewDatabase:
    def __init__(self, db_path: str = "reviews.db"):
        """
        Initialize the database connection and create the table if it doesn't exist.
        
        Args:
            db_path: Path to the SQLite database file.
        """
        self.db_path = db_path
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        """Creates and returns a database connection."""
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        """Creates the reviews table if it does not exist."""
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            monday_id TEXT UNIQUE NOT NULL,
            company_name TEXT NOT NULL,
            review_text TEXT,
            generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            input_hash TEXT
        );
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(create_table_sql)
                conn.commit()
        except sqlite3.Error as e:
            logger.error(f"Error initializing database: {e}")
            raise

    def get_review(self, monday_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieves a review by Monday ID.
        
        Args:
            monday_id: The unique ID of the item in Monday.com.
            
        Returns:
            A dictionary containing the review data if found, else None.
        """
        query = "SELECT * FROM reviews WHERE monday_id = ?"
        try:
            with self._get_connection() as conn:
                # Return rows as dictionaries for easier consumption
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute(query, (monday_id,))
                row = cursor.fetchone()
                if row:
                    return dict(row)
                return None
        except sqlite3.Error as e:
            logger.error(f"Error retrieving review for {monday_id}: {e}")
            return None

    def save_review(self, monday_id: str, company_name: str, review_text: str, input_hash: str) -> None:
        """
        Saves or updates a review.
        
        Args:
            monday_id: The unique ID of the item.
            company_name: The name of the company.
            review_text: The generated review content.
            input_hash: Hash of the input data used to generate the review.
        """
        upsert_sql = """
        INSERT INTO reviews (monday_id, company_name, review_text, input_hash, generated_at)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(monday_id) DO UPDATE SET
            company_name=excluded.company_name,
            review_text=excluded.review_text,
            input_hash=excluded.input_hash,
            generated_at=excluded.generated_at;
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(upsert_sql, (monday_id, company_name, review_text, input_hash, datetime.now()))
                conn.commit()
        except sqlite3.Error as e:
            logger.error(f"Error saving review for {monday_id}: {e}")
            raise
