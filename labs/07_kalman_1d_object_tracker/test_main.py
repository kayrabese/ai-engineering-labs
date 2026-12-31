import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from main import KalmanFilter1D

def test_kalman_initialization():
    kf = KalmanFilter1D()
    assert kf.state.x == 0.0
    assert kf.state.v == 0.0
    assert kf.state.P > 0.0

def test_kalman_single_step():
    kf = KalmanFilter1D(process_variance=1e-5, measurement_variance=0.1, initial_error=1.0)
    # Ilk olcum 5.0 olsun
    x, v = kf.step(z=5.0, dt=1.0)
    # Olcume dogru yaklasmasini bekliyoruz (0'dan 5'e)
    assert 0.0 < x < 5.0
    assert kf.state.P < 1.0  # Guven artmali, hata azalmalı

def test_kalman_tracking_convergence():
    kf = KalmanFilter1D(process_variance=1e-4, measurement_variance=0.01)
    # Sabit bir konuma (10.0) dogrusal gurultulu yaklasim
    measurements = [9.8, 10.2, 9.9, 10.1, 10.0]
    last_x = 0.0
    for m in measurements:
        last_x, _ = kf.step(z=m, dt=1.0)
    
    # Filtrelenmis deger 10.0'a cok yakin olmali
    assert abs(last_x - 10.0) < 0.2
