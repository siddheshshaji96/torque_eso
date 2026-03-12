import sqlite3
from contextlib import closing
from typing import List, Optional, Dict, Any
import os

from utils.config_manager import get_config


class EventRepository:
    def __init__(self):
        self.db_file = get_config().db_source

        # Ensure the folder exists
        folder = os.path.dirname(self.db_file)
        if folder and not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)

        self._init_db()

    def _init_db(self):
        """Initialize the database and create the events table if it doesn't exist."""
        with sqlite3.connect(self.db_file) as conn:
            with closing(conn.cursor()) as cursor:
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS events (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        campaign_id INTEGER,
                        block TEXT NOT NULL,
                        status INTEGER NOT NULL DEFAULT 0,
                        reason TEXT,
                        master_campaign_id INTEGER NOT NULL,
                        delivery_id TEXT NOT NULL,
                        locale TEXT NOT NULL,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                    );
                """)
                cursor.execute("""              
                    CREATE TABLE IF NOT EXISTS translations (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        master_campaign_id INTEGER NOT NULL,
                        locale_code TEXT NOT NULL,
                        status TEXT NOT NULL,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        UNIQUE (master_campaign_id, locale_code)
                    );
                """)
            conn.commit()

    def add_event(self,
                  block: str,
                  master_campaign_id: int,
                  delivery_id: str,
                  locale: str,
                  campaign_id: Optional[int] = None,
                  status: int = 0,
                  reason: Optional[str] = None) -> int:
        """Add a new event to the database and return its ID."""
        with sqlite3.connect(self.db_file) as conn:
            with closing(conn.cursor()) as cursor:
                cursor.execute("""
                    INSERT INTO events (campaign_id, block, status, reason, master_campaign_id, delivery_id, locale)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (campaign_id, block, status, reason, master_campaign_id, delivery_id, locale))
                event_id = cursor.lastrowid
            conn.commit()
        return event_id

    def get_events(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Retrieve the most recent events as a list of dicts, ordered by timestamp descending."""
        with sqlite3.connect(self.db_file) as conn:
            conn.row_factory = sqlite3.Row
            with closing(conn.cursor()) as cursor:
                cursor.execute("""
                    SELECT id, campaign_id, block, status, reason, master_campaign_id, delivery_id, locale, timestamp
                    FROM events
                    ORDER BY timestamp DESC
                    LIMIT ?
                """, (limit,))
                return [dict(row) for row in cursor.fetchall()]

    def get_event_by_id(self, event_id: int) -> Optional[Dict[str, Any]]:
        """Retrieve a single event by its ID as a dict."""
        with sqlite3.connect(self.db_file) as conn:
            conn.row_factory = sqlite3.Row
            with closing(conn.cursor()) as cursor:
                cursor.execute("""
                    SELECT id, campaign_id, block, status, reason, master_campaign_id, delivery_id, locale, timestamp
                    FROM events
                    WHERE id = ?
                """, (event_id,))
                row = cursor.fetchone()
                return dict(row) if row else None

    def get_events_by_delivery_id(self, delivery_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a single event by its ID as a dict."""
        with sqlite3.connect(self.db_file) as conn:
            conn.row_factory = sqlite3.Row
            with closing(conn.cursor()) as cursor:
                cursor.execute("""
                    SELECT id, campaign_id, block, status, reason, master_campaign_id, delivery_id, locale, timestamp
                    FROM events
                    WHERE delivery_id = ?
                """, (delivery_id,))
                row = cursor.fetchone()
                return [dict(row) for row in cursor.fetchall()]

    def update_event_status(self, event_id: int, new_status: int, reason: Optional[str] = None):
        """Update the status and optionally the reason of an existing event."""
        with sqlite3.connect(self.db_file) as conn:
            with closing(conn.cursor()) as cursor:
                if reason is not None:
                    cursor.execute("""
                        UPDATE events
                        SET status = ?, reason = ?
                        WHERE id = ?
                    """, (new_status, reason, event_id))
                else:
                    cursor.execute("""
                        UPDATE events
                        SET status = ?
                        WHERE id = ?
                    """, (new_status, event_id))
            conn.commit()

    def delete_event(self, event_id: int):
        """Delete an event by its ID."""
        with sqlite3.connect(self.db_file) as conn:
            with closing(conn.cursor()) as cursor:
                cursor.execute("DELETE FROM events WHERE id = ?", (event_id,))
            conn.commit()


    def create_translation(self,master_campaign_id: int, locale_code: str, status: str) -> int:
        with sqlite3.connect(self.db_file) as conn:
            with closing(conn.cursor()) as cursor:
                query = """
                    INSERT OR IGNORE INTO translations (master_campaign_id, locale_code, status)
                    VALUES (?, ?, ?)
                """
                
                cursor.execute(query, (master_campaign_id, locale_code, status))
                conn.commit()
                inserted_id = cursor.lastrowid
                return inserted_id
            

    def get_all_translations(self):
        with sqlite3.connect(self.db_file) as conn:
            with closing(conn.cursor()) as cursor:
                query = "SELECT * FROM translations"
                cursor.execute(query)
                rows = cursor.fetchall()
                return rows
            
    def get_all_translations_by_master_campaign_id(self, master_campaign_id: int):
        with sqlite3.connect(self.db_file) as conn:
            conn.row_factory = sqlite3.Row
            with closing(conn.cursor()) as cursor:
                query = "SELECT * FROM translations where master_campaign_id = ?"
                cursor.execute(query, (master_campaign_id,))
                rows = cursor.fetchall()
                return rows

