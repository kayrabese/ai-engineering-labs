import sqlite3
from typing import List, Dict, Any

class SensorAnomalyDetector:
    def __init__(self, db_path: str = ":memory:"):
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self._create_schema()

    def _create_schema(self) -> None:
        cursor = self.conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS sensor_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sensor_id TEXT NOT NULL,
                timestamp INTEGER NOT NULL,
                value REAL NOT NULL
            )
            """
        )
        self.conn.commit()

    def insert_batch(self, records: List[Dict[str, Any]]) -> None:
        cursor = self.conn.cursor()
        cursor.executemany(
            """
            INSERT INTO sensor_logs (sensor_id, timestamp, value)
            VALUES (:sensor_id, :timestamp, :value)
            """,
            records,
        )
        self.conn.commit()

    def detect_anomalies(self, threshold: float = 2.0) -> List[Dict[str, Any]]:
        """
        SQLite Window Functions kullanarak hareketli ortalama ve sapmalara gore
        anomali tespiti yapar. Ortalama degeri ve LAG ile bir onceki degeri kullanarak
        ani sicramalari yakalar.
        """
        query = """
        WITH window_stats AS (
            SELECT 
                id,
                sensor_id,
                timestamp,
                value,
                AVG(value) OVER (
                    PARTITION BY sensor_id 
                    ORDER BY timestamp 
                    ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
                ) as moving_avg,
                LAG(value, 1) OVER (
                    PARTITION BY sensor_id 
                    ORDER BY timestamp
                ) as prev_value
            FROM sensor_logs
        )
        SELECT 
            id,
            sensor_id,
            timestamp,
            value,
            ROUND(moving_avg, 2) as moving_avg,
            prev_value
        FROM window_stats
        WHERE prev_value IS NOT NULL 
          AND ABS(value - prev_value) > ?
        ORDER BY timestamp ASC;
        """
        cursor = self.conn.cursor()
        cursor.execute(query, (threshold,))
        columns = [column[0] for column in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def close(self) -> None:
        self.conn.close()
