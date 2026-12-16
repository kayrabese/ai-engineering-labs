import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from main import AnomalyDetector, SensorReading
import statistics

def test_window_anomaly_detection():
    """Window fonksiyonu ile anomali tespiti testi."""
    detector = AnomalyDetector()
    
    # Sabit veri seti (5 normal, 1 anomali, 4 normal)
    readings = [
        SensorReading('2024-01-15 10:00:00', 'sensor_a', 10.0),
        SensorReading('2024-01-15 10:01:00', 'sensor_a', 10.2),
        SensorReading('2024-01-15 10:02:00', 'sensor_a', 10.1),
        SensorReading('2024-01-15 10:03:00', 'sensor_a', 10.3),
        SensorReading('2024-01-15 10:04:00', 'sensor_a', 10.2),
        SensorReading('2024-01-15 10:05:00', 'sensor_a', 20.0),  # Anomali (ortalama ~10.2, std ~0.1)
        SensorReading('2024-01-15 10:06:00', 'sensor_a', 10.4),
        SensorReading('2024-01-15 10:07:00', 'sensor_a', 10.3),
        SensorReading('2024-01-15 10:08:00', 'sensor_a', 10.5),
        SensorReading('2024-01-15 10:09:00', 'sensor_a', 10.4),
    ]
    
    detector.insert_readings(readings)
    
    # Window boyutu 5, threshold 1.5 (z-score > 1.5)
    anomalies = detector.detect_anomalies_window('sensor_a', window_size=5, threshold=1.5)
    
    # Sadece 5. indeks (10:05:00) anomali olmali
    anomaly_found = False
    for i, (ts, sid, val, avg, is_anom) in enumerate(anomalies):
        if i == 5:  # 10:05:00
            assert is_anom == True, f"Beklenen anomali {ts} icin is_anom=True"
            anomaly_found = True
        elif i >= 4 and i != 5:  # Pencere dolduktan sonraki digerleri (anomali haric)
            assert is_anom == False, f"Beklenmeyen anomali {ts} icin is_anom=False"
    
    assert anomaly_found, "En az bir anomali tespit edilmeli"
    
    # Toplam sonuc sayisi kontrolu
    assert len(anomalies) == len(readings)
    
    detector.close()

def test_lag_anomaly_detection():
    """LAG fonksiyonu ile anomali tespiti testi."""
    detector = AnomalyDetector()
    
    readings = [
        SensorReading('2024-01-15 10:00:00', 'sensor_b', 100.0),
        SensorReading('2024-01-15 10:01:00', 'sensor_b', 102.0),  # %2 degisim
        SensorReading('2024-01-15 10:02:00', 'sensor_b', 120.0),  # %17.6 degisim (threshold 15% uzeri)
        SensorReading('2024-01-15 10:03:00', 'sensor_b', 118.0),  # %1.7 degisim
    ]
    
    detector.insert_readings(readings)
    
    # Threshold %15
    anomalies = detector.detect_anomalies_lag('sensor_b', threshold_percent=15.0)
    
    # Ilk kayit icin onceki deger yok
    assert anomalies[0][4] is None  # percent_change
    assert anomalies[0][5] == False  # is_anomaly
    
    # Ikinci kayit: %2 degisim, anomali degil
    assert anomalies[1][5] == False
    
    # Ucuncu kayit: %17.6 degisim, anomali OLMALI
    assert anomalies[2][5] == True
    assert anomalies[2][4] is not None
    assert anomalies[2][4] > 15.0  # percent_change > threshold
    
    # Dorduncu kayit: %1.7 degisim, anomali degil
    assert anomalies[3][5] == False
    
    detector.close()

def test_statistics_calculation():
    """Temel istatistiklerin dogru hesaplandigini test et."""
    detector = AnomalyDetector()
    
    readings = [
        SensorReading('2024-01-15 10:00:00', 'sensor_c', 5.0),
        SensorReading('2024-01-15 10:01:00', 'sensor_c', 10.0),
        SensorReading('2024-01-15 10:02:00', 'sensor_c', 15.0),
    ]
    
    detector.insert_readings(readings)
    
    stats = detector.get_statistics('sensor_c')
    
    # Matematiksel dogrulama
    assert stats['count'] == 3
    assert stats['avg'] == 10.0  # (5+10+15)/3 = 10
    assert stats['min'] == 5.0
    assert stats['max'] == 15.0
    
    # Standart sapma: sqrt(((5-10)^2 + (10-10)^2 + (15-10)^2) / 2) = sqrt(50/2) = 5
    expected_std = 5.0
    assert abs(stats['std_dev'] - expected_std) < 0.001
    
    detector.close()

def test_empty_sensor():
    """Bos sensor verisi icin test."""
    detector = AnomalyDetector()
    
    # Bos sensor icin window anomali tespiti
    anomalies = detector.detect_anomalies_window('nonexistent_sensor', window_size=5)
    assert len(anomalies) == 0
    
    # Bos sensor icin LAG anomali tespiti
    lag_anomalies = detector.detect_anomalies_lag('nonexistent_sensor')
    assert len(lag_anomalies) == 0
    
    # Bos sensor istatistikleri
    stats = detector.get_statistics('nonexistent_sensor')
    assert stats['count'] == 0
    assert stats['avg'] is None
    assert stats['min'] is None
    assert stats['max'] is None
    assert stats['std_dev'] is None
    
    detector.close()

def test_window_anomaly_with_correct_threshold():
    """Dogru threshold degeri ile anomali tespiti testi."""
    detector = AnomalyDetector()
    
    # Daha belirgin anomali iceren veri seti
    # NOT: Pencere hesaplamasinda dikkat! 5. indeks icin pencere:
    # [10.0, 10.1, 10.2, 10.1, 25.0] degil!
    # 5. indeks (i=5) icin pencere: values[1:6] = [10.1, 10.2, 10.1, 10.0, 25.0]
    readings = [
        SensorReading('2024-01-15 10:00:00', 'sensor_d', 10.0),
        SensorReading('2024-01-15 10:01:00', 'sensor_d', 10.1),
        SensorReading('2024-01-15 10:02:00', 'sensor_d', 10.2),
        SensorReading('2024-01-15 10:03:00', 'sensor_d', 10.1),
        SensorReading('2024-01-15 10:04:00', 'sensor_d', 10.0),
        SensorReading('2024-01-15 10:05:00', 'sensor_d', 25.0),  # Cok belirgin anomali
        SensorReading('2024-01-15 10:06:00', 'sensor_d', 10.3),
    ]
    
    detector.insert_readings(readings)
    
    # Window boyutu 5, threshold 1.5 ile test et
    anomalies = detector.detect_anomalies_window('sensor_d', window_size=5, threshold=1.5)
    
    # 5. indeks (10:05:00) anomali olmali
    # Pencere: [10.1, 10.2, 10.1, 10.0, 25.0]
    # Ortalama: ~13.08, std: ~6.38
    # z-score: |25.0 - 13.08| / 6.38 ≈ 1.87
    # threshold=1.5 oldugu icin 1.87 > 1.5 -> ANOMALI
    
    anomaly_found = False
    for i, (ts, sid, val, avg, is_anom) in enumerate(anomalies):
        if i == 5:  # 10:05:00
            assert is_anom == True, f"Beklenen anomali {ts} icin is_anom=True (threshold=1.5)"
            anomaly_found = True
    
    assert anomaly_found, "Anomali tespit edilmeli"
    
    # Ek kontrol: 6. indeks (10:06:00) anomali OLMAMALI
    # Pencere: [10.2, 10.1, 10.0, 25.0, 10.3]
    # Ortalama: ~13.12, std: ~6.68
    # z-score: |10.3 - 13.12| / 6.68 ≈ 0.42
    for i, (ts, sid, val, avg, is_anom) in enumerate(anomalies):
        if i == 6:  # 10:06:00
            assert is_anom == False, f"Beklenmeyen anomali {ts} icin is_anom=False"
    
    detector.close()
