import time
import statistics
from dataclasses import dataclass
from typing import List, Dict, Any

@dataclass
class InferenceSample:
    timestamp: float
    latency_ms: float

class EdgeProfiler:
    def __init__(self, sla_threshold_ms: float = 33.3):
        self.sla_threshold_ms = sla_threshold_ms
        self.samples: List[InferenceSample] = []

    def record_inference(self, latency_ms: float) -> None:
        if latency_ms < 0:
            raise ValueError("Gecikme suresi negatif olamaz.")
        self.samples.append(InferenceSample(timestamp=time.time(), latency_ms=latency_ms))

    def clear(self) -> None:
        self.samples.clear()

    def get_percentile(self, percentile: float) -> float:
        if not self.samples:
            return 0.0
        latencies = sorted([s.latency_ms for s in self.samples])
        k = (len(latencies) - 1) * (percentile / 100.0)
        f = int(k)
        c = int(k) + 1
        if c >= len(latencies):
            return latencies[-1]
        if f == c:
            return latencies[f]
        d0 = latencies[f] * (c - k)
        d1 = latencies[c] * (k - f)
        return d0 + d1

    def compute_metrics(self) -> Dict[str, Any]:
        if not self.samples:
            return {
                "total_frames": 0,
                "fps": 0.0,
                "p50_ms": 0.0,
                "p95_ms": 0.0,
                "p99_ms": 0.0,
                "sla_violation_rate": 0.0
            }

        latencies = [s.latency_ms for s in self.samples]
        total_frames = len(latencies)
        
        if total_frames > 1:
            duration = self.samples[-1].timestamp - self.samples[0].timestamp
            fps = (total_frames - 1) / duration if duration > 0 else float('inf')
        else:
            fps = 1000.0 / latencies[0] if latencies[0] > 0 else 0.0

        p50 = self.get_percentile(50)
        p95 = self.get_percentile(95)
        p99 = self.get_percentile(99)

        violations = sum(1 for l in latencies if l > self.sla_threshold_ms)
        sla_violation_rate = (violations / total_frames) * 100.0

        return {
            "total_frames": total_frames,
            "fps": round(fps, 2),
            "p50_ms": round(p50, 2),
            "p95_ms": round(p95, 2),
            "p99_ms": round(p99, 2),
            "sla_violation_rate": round(sla_violation_rate, 2)
        }
