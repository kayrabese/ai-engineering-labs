import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

import math
import pytest
from main import UncertaintySampler

def test_uncertainty_metrics():
    sampler = UncertaintySampler()
    
    # Test 1: Mukemmel emin olunan durum (Entropy = 0)
    probs_certain = [1.0, 0.0, 0.0]
    assert sampler.shannon_entropy(probs_certain) == 0.0
    
    # Test 2: Tam belirsiz / uniform dagilim (Max entropy for 2 classes = 1.0)
    probs_uniform_2 = [0.5, 0.5]
    assert math.isclose(sampler.shannon_entropy(probs_uniform_2), 1.0, abs_tol=1e-5)
    
    # Test 3: Margin Sampling dogrulamasi
    # p1 = 0.6, p2 = 0.4 -> margin = 0.2 -> uncertainty = 0.8
    probs_margin = [0.6, 0.4]
    assert math.isclose(sampler.margin_sampling(probs_margin), 0.8, abs_tol=1e-5)

def test_uncertainty_sampler_selection():
    sampler = UncertaintySampler()
    dataset = {
        "img_1": [0.9, 0.1],   # Dusuk belirsizlik
        "img_2": [0.5, 0.5],   # Yuksek belirsizlik (Entropy 1.0)
        "img_3": [0.4, 0.6],   # Yuksek belirsizlik (Margin ayni)
        "img_4": [0.8, 0.2]    # Orta belirsizlik
    }
    
    selected = sampler.select_samples(dataset, strategy='entropy', top_k=2)
    
    assert len(selected) == 2
    top_ids = {item[0] for item in selected}
    assert "img_2" in top_ids or "img_3" in top_ids

def test_error_handling():
    sampler = UncertaintySampler()
    
    # Gecersiz olasilik toplami
    with pytest.raises(ValueError):
        sampler.shannon_entropy([0.5, 0.2])
        
    # Bos liste
    with pytest.raises(ValueError):
        sampler.shannon_entropy([])
        
    # Gecersiz strateji
    with pytest.raises(ValueError):
        sampler.select_samples({"a": [0.5, 0.5]}, strategy='invalid_strat', top_k=1)
