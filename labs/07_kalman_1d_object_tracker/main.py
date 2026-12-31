import math
from dataclasses import dataclass

@dataclass
class KalmanState:
    x: float  # Konum (Position)
    v: float  # Hiz (Velocity)
    P: float  # Hata Kovaryansi (Error Covariance)

class KalmanFilter1D:
    def __init__(self, process_variance: float = 1e-5, measurement_variance: float = 0.1, initial_error: float = 1.0):
        self.Q = process_variance
        self.R = measurement_variance
        self.state = KalmanState(x=0.0, v=0.0, P=initial_error)

    def predict(dt: float = 1.0) -> None:
        # Baz sinif icinde state guncellemesi icin yardimci metod
        pass

    def step(self, z: float, dt: float = 1.0) -> tuple[float, float]:
        """
        1D Kalman Filtresi Tahmin ve Guncelleme Adimi.
        z: Gurultulu olcum degeri (Measurement)
        dt: Zaman farki (Time step)
        Donus: (Guncellenmis Konum, Guncellenmis Hiz)
        """
        # 1. Predict (Tahmin)
        # x_k = x_{k-1} + v_{k-1} * dt
        x_pred = self.state.x + self.state.v * dt
        # P_k = P_{k-1} + Q
        P_pred = self.state.P + self.Q

        # 2. Update (Guncelleme)
        # Kalman Kazanci (Kalman Gain): K = P_pred / (P_pred + R)
        S = P_pred + self.R
        K = P_pred / S if S != 0 else 0.0

        # x = x_pred + K * (z - x_pred)
        self.state.x = x_pred + K * (z - x_pred)
        # v = v (Sabit hiz modeli varsayimiyla basit guncelleme)
        # P = (1 - K) * P_pred
        self.state.P = (1.0 - K) * P_pred

        return self.state.x, self.state.v
