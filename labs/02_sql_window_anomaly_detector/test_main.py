import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pytest
from main import SensorAnomalyDetector

@pytest.fixture
def py_detector():
    detector = SensorAnomalyDetector()
    yield detector
    detector.close()

def test_schema_and_insertion(py_detector):
    data = [
        {"sensor_id": "S1", "timestamp": 1, "value": 10.0},
        {"sensor_id": "S1", "timestamp": 2, "value": 10.5}
    ]
    py_detector.insert_batch(data)
    cursor = py_detector.conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM sensor_logs")
    count = cursor.fetchone()[0]
    assert count == 2

def test_anomaly_detection_lag(py_detector):
    data = [
        {"sensor_id": "S1", "timestamp": 1, "value": 10.0},
        {"sensor_id": "S1", "timestamp": 2, "value": 10.2},
        {"sensor_id": "S1", "timestamp": 3, "value": 25.0},
        {"sensor_id": "S1", "timestamp": 4, "value": 10.5}
    ]
    py_detector.insert_batch(data)
    anomalies = py_detector.detect_anomalies(threshold=5.0)
    
    assert len(anomalies) == 2
    assert anomalies[0]["value"] == 25.0
    assert anomalies[0]["prev_value"] == 10.2
    assert anomalies[1]["value"] == 10.5
    assert anomalies[1]["prev_value"] == 25.0

def test_no_anomaly(py_detector):
    data = [
        {"sensor_id": "S2", "timestamp": 1, "value": 50.0},
        {"sensor_id": "S2", "timestamp": 2, "value": 50.5},
        {"sensor_id": "S2", "timestamp": 3, "value": 51.0}
    ]
    py_detector.insert_batch(data)
    anomalies = py_detector.detect_anomalies(threshold=2.0)
    assert len(anomalies) == 0
