import math
from dataclasses import dataclass
from typing import List, Dict, Tuple

class UncertaintySampler:
    """
    Aktif ogrenme sureclerinde veri etiketleme maliyetini dusurmek icin 
    olasilik dagilimlarina dayali belirsizlik orneklemesi (Uncertainty Sampling) yapar.
    """
    
    @staticmethod
    def shannon_entropy(probabilities: List[float]) -> float:
        """
        Shannon Entropisi hesaplar: H(x) = -sum(p * log2(p))
        Yuksek entropi yuksek belirsizlik anlamina gelir.
        """
        if not probabilities:
            raise ValueError("Olasilik listesi bos olamaz.")
        
        if not math.isclose(sum(probabilities), 1.0, abs_tol=1e-5):
            raise ValueError("Olasiliklarin toplami 1.0 olmalidir.")
            
        entropy = 0.0
        for p in probabilities:
            if p > 0.0:
                entropy -= p * math.log2(p)
        return entropy

    @staticmethod
    def margin_sampling(probabilities: List[float]) -> float:
        """
        Margin Sampling hesaplar: 1 - (p_1 - p_2)
        Burada p_1 en yuksek olasilik, p_2 ise ikinci en yuksek olasiliktir.
        Kucuk margin yuksek belirsizlik demektir, bu yuzden 1 - margin ile 
        belirsizlik skoru buyuk olana cevrilir.
        """
        if not probabilities:
            raise ValueError("Olasilik listesi bos olamaz.")
            
        if len(probabilities) == 1:
            return 0.0
            
        sorted_probs = sorted(probabilities, reverse=True)
        p1 = sorted_probs[0]
        p2 = sorted_probs[1]
        
        margin = p1 - p2
        uncertainty = 1.0 - margin
        return uncertainty

    def select_samples(self, dataset_probs: Dict[str, List[float]], strategy: str = 'entropy', top_k: int = 2) -> List[Tuple[str, float]]:
        """
        Verilen veri kumesi olasiliklari icinden en yuksek belirsizlige sahip top_k ornegini secer.
        
        Args:
            dataset_probs: Ornek ID'lerini ve model olasilik dagilimlarini iceren sozluk.
            strategy: 'entropy' veya 'margin'.
            top_k: Secilecek ornek sayisi.
            
        Returns:
            (ornek_id, belirsizlik_skoru) seklinde azalan sirada liste.
        """
        if top_k <= 0:
            return []
            
        scores = []
        for sample_id, probs in dataset_probs.items():
            if strategy == 'entropy':
                score = self.shannon_entropy(probs)
            elif strategy == 'margin':
                score = self.margin_sampling(probs)
            else:
                raise ValueError(f"Gecersiz strateji: {strategy}. 'entropy' veya 'margin' kullanin.")
            scores.append((sample_id, score))
            
        scores.sort(key=lambda x: x[1], reverse=True)
        
        return scores[:top_k]
