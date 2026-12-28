import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pytest
from main import EdgeProfiler

def test_edge_profiler_metrics():
    profiler = EdgeProfiler(sla_threshold_ms=20.0)
    
    latencies = [10.0, 15.0, 20.0, 25.0, 30.0]
    for lat in latencies:
        profiler.record_inference(lat)

    metrics = profiler.compute_metrics()

    assert metrics["total_frames"] == 5
    assert metrics["p50_ms"] == 20.0
    assert metrics[
        "p95_ms"
    ] == 29.0
    assert metrics["p99_ms"] == 29.8
    assert metrics["sla_violation_rate"] == 40.0

def test_edge_profiler_empty():
    profiler = EdgeProfiler()
    metrics = profiler.compute_metrics()
    
    assert metrics["total_frames"] == 0
    assert metrics["fps"] == 0.0
    assert metrics["p50_ms"] == 0.0
    assert metrics["sla_violation_rate"] == 0.0

def test_edge_profiler_invalid_input():
    profiler = EdgeProfiler()
    with pytest.raises(ValueError):
        profiler.record_inference(-5.0)
