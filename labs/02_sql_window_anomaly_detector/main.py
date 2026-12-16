import sqlite3
import statistics
from dataclasses import dataclass
from typing import List, Optional, Tuple
import math

@dataclass
class SensorReading:
    """Tek bir sensor okumasini temsil eder."""
    timestamp: str  # ISO format: '2024-01-15 10:30:00'
    sensor_id: str  # Orn: 'temp_sensor_1'
    value: float    # Okunan deger

class AnomalyDetector:
    """SQLite window fonksiyonlari ile anomali tespiti yapan sinif."""
    
    def __init__(self, db_path: str = ':memory:'):
        """Hafizada veya dosyada veritabani baslat."""
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()
    
    def _create_tables(self) -> None:
        """Sensor okumalari tablosunu olustur."""
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sensor_readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                sensor_id TEXT NOT NULL,
                value REAL NOT NULL
            )
        """)
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_sensor_time ON sensor_readings(sensor_id, timestamp)")
        self.conn.commit()
    
    def insert_readings(self, readings: List[SensorReading]) -> None:
        """Toplu sensor okumalarini veritabanina ekle."""
        cursor = self.conn.cursor()
        data = [(r.timestamp, r.sensor_id, r.value) for r in readings]
        cursor.executemany(
            "INSERT INTO sensor_readings (timestamp, sensor_id, value) VALUES (?, ?, ?)",
            data
        )
        self.conn.commit()
    
    def detect_anomalies_window(self, sensor_id: str, window_size: int = 5, threshold: float = 2.0) -> List[Tuple]:
        """
        Window fonksiyonlari (AVG OVER, LAG) kullanarak anomali tespiti.
        
        Anomali kosulu: |mevcut_deger - hareketli_ortalama| > (threshold * standart_sapma)
        
        Args:
            sensor_id: Analiz edilecek sensor ID.
            window_size: Hareketli ortalama penceresi (satir sayisi).
            threshold: Standart sapma carpani (z-score benzeri).
        
        Returns:
            List[Tuple]: (timestamp, sensor_id, value, moving_avg, is_anomaly)
        """
        cursor = self.conn.cursor()
        
        # Tum sensor verilerini al (sirali)
        cursor.execute("""
            SELECT timestamp, value
            FROM sensor_readings
            WHERE sensor_id = ?
            ORDER BY timestamp
        """, (sensor_id,))
        rows = cursor.fetchall()
        
        if len(rows) < window_size:
            return []
        
        # Verileri listelere ayir
        timestamps = [row['timestamp'] for row in rows]
        values = [row['value'] for row in rows]
        
        # Hareketli ortalama ve anomali tespiti
        results = []
        for i in range(len(values)):
            if i < window_size - 1:
                # Pencere dolmadan once None
                results.append((timestamps[i], sensor_id, values[i], None, False))
                continue
            
            # Pencere icindeki degerler
            window_values = values[i - window_size + 1:i + 1]
            moving_avg = statistics.mean(window_values)
            
            # Standart sapma (penceredeki verilerden)
            if len(window_values) > 1:
                std_dev = statistics.stdev(window_values)
            else:
                std_dev = 0.0
            
            # Anomali kontrolu
            is_anomaly = False
            if std_dev > 0:
                z_score = abs(values[i] - moving_avg) / std_dev
                is_anomaly = z_score > threshold
            
            results.append((timestamps[i], sensor_id, values[i], round(moving_avg, 4), is_anomaly))
        
        return results
    
    def detect_anomalies_lag(self, sensor_id: str, threshold_percent: float = 20.0) -> List[Tuple]:
        """
        LAG window fonksiyonu ile onceki deger karsilastirmasi yaparak anomali tespiti.
        
        Anomali kosulu: |mevcut_deger - onceki_deger| / onceki_deger * 100 > threshold_percent
        
        Args:
            sensor_id: Analiz edilecek sensor ID.
            threshold_percent: Yuzdelik degisim esigi.
        
        Returns:
            List[Tuple]: (timestamp, sensor_id, value, prev_value, percent_change, is_anomaly)
        """
        cursor = self.conn.cursor()
        
        # LAG fonksiyonu ile onceki degeri al
        cursor.execute("""
            SELECT 
                timestamp,
                value,
                LAG(value, 1) OVER (ORDER BY timestamp) as prev_value
            FROM sensor_readings
            WHERE sensor_id = ?
            ORDER BY timestamp
        """, (sensor_id,))
        rows = cursor.fetchall()
        
        results = []
        for row in rows:
            timestamp = row['timestamp']
            value = row['value']
            prev_value = row['prev_value']
            
            is_anomaly = False
            percent_change = None
            
            if prev_value is not None and prev_value != 0:
                percent_change = abs((value - prev_value) / prev_value * 100)
                is_anomaly = percent_change > threshold_percent
            
            results.append((
                timestamp, 
                sensor_id, 
                value, 
                prev_value, 
                round(percent_change, 2) if percent_change is not None else None,
                is_anomaly
            ))
        
        return results
    
    def get_statistics(self, sensor_id: str) -> dict:
        """Sensor icin temel istatistikleri hesapla."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT 
                COUNT(*) as count,
                AVG(value) as avg,
                MIN(value) as min,
                MAX(value) as max
            FROM sensor_readings
            WHERE sensor_id = ?
        """, (sensor_id,))
        
        row = cursor.fetchone()
        
        # Standart sapmayi Python ile hesapla
        std_dev = None
        if row['count'] > 0:
            # Tum degerleri al
            cursor.execute("""
                SELECT value
                FROM sensor_readings
                WHERE sensor_id = ?
            """, (sensor_id,))
            values = [r['value'] for r in cursor.fetchall()]
            
            if len(values) > 1:
                std_dev = statistics.stdev(values)
            else:
                std_dev = 0.0
        
        return {
            'count': row['count'],
            'avg': row['avg'],
            'min': row['min'],
            'max': row['max'],
            'std_dev': std_dev
        }
    
    def close(self) -> None:
        """Veritabani baglantisini kapat."""
        self.conn.close()


def main() -> None:
    """Ornek kullanim: Sensor verisi uret ve anomali tespiti yap."""
    # Ornek sensor verileri
    readings = [
        SensorReading('2024-01-15 10:00:00', 'temp_sensor_1', 25.0),
        SensorReading('2024-01-15 10:01:00', 'temp_sensor_1', 25.2),
        SensorReading('2024-01-15 10:02:00', 'temp_sensor_1', 25.1),
        SensorReading('2024-01-15 10:03:00', 'temp_sensor_1', 25.3),
        SensorReading('2024-01-15 10:04:00', 'temp_sensor_1', 25.2),
        SensorReading('2024-01-15 10:05:00', 'temp_sensor_1', 30.0),  # Anomali
        SensorReading('2024-01-15 10:06:00', 'temp_sensor_1', 25.4),
        SensorReading('2024-01-15 10:07:00', 'temp_sensor_1', 25.3),
        SensorReading('2024-01-15 10:08:00', 'temp_sensor_1', 25.5),
        SensorReading('2024-01-15 10:09:00', 'temp_sensor_1', 25.4),
    ]
    
    detector = AnomalyDetector()
    
    try:
        # Verileri ekle
        detector.insert_readings(readings)
        
        # Istatistikleri goster
        stats = detector.get_statistics('temp_sensor_1')
        print(f"Sensor Istatistikleri: {stats}")
        
        # Window fonksiyonu ile anomali tespiti
        print("\nWindow Fonksiyonu ile Anomali Tespiti:")
        anomalies = detector.detect_anomalies_window('temp_sensor_1', window_size=5, threshold=2.0)
        for ts, sid, val, avg, is_anom in anomalies:
            if is_anom:
                print(f"  ANOMALI: {ts} - Deger: {val}, Ortalama: {avg}")
        
        # LAG fonksiyonu ile anomali tespiti
        print("\nLAG Fonksiyonu ile Anomali Tespiti:")
        lag_anomalies = detector.detect_anomalies_lag('temp_sensor_1', threshold_percent=15.0)
        for ts, sid, val, prev, pct, is_anom in lag_anomalies:
            if is_anom:
                print(f"  ANOMALI: {ts} - Deger: {val}, Onceki: {prev}, Degisim: {pct}%")
    
    finally:
        detector.close()

if __name__ == '__main__':
    main()
