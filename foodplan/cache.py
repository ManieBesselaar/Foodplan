import sqlite3
import json
import time

class CacheManager:
    def __init__(self, db_path="food_cache.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self.create_table()

    def create_table(self):
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS cache (
                    query TEXT PRIMARY KEY,
                    response TEXT,
                    timestamp REAL
                )
            """)

    def get(self, query, max_age_seconds=86400): # Default max age: 24 hours
        with self.conn:
            cursor = self.conn.execute(
                "SELECT response, timestamp FROM cache WHERE query = ?", (query,)
            )
            row = cursor.fetchone()
            if row:
                response_json, timestamp = row
                if time.time() - timestamp < max_age_seconds:
                    return json.loads(response_json)
        return None

    def set(self, query, response):
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO cache (query, response, timestamp) VALUES (?, ?, ?)",
                (query, json.dumps(response), time.time())
            )

    def __del__(self):
        self.conn.close()
