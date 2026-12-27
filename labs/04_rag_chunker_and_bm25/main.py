import math
import re
from typing import List, Dict, Tuple

class TextChunker:
    """Metni kayan pencere (sliding-window) stratejisiyle paralara boler."""
    def __init__(self, chunk_size: int = 100, chunk_overlap: int = 20):
        if chunk_size <= 0:
            raise ValueError("chunk_size 0'dan buyuk olmalidir.")
        if chunk_overlap < 0:
            raise ValueError("chunk_overlap 0'dan kucuk olamaz.")
        if chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap, chunk_size'dan kucuk olmalidir.")
        
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk(self, text: str) -> List[str]:
        if not text.strip():
            return []
        
        words = text.split()
        if not words:
            return []

        chunks = []
        step = self.chunk_size - self.chunk_overlap
        
        for i in range(0, len(words), step):
            chunk_words = words[i:i + self.chunk_size]
            chunks.append(" ".join(chunk_words))
            if i + self.chunk_size >= len(words):
                break
                
        return chunks


class BM25Retriever:
    """Harici kutuphane kullanmadan sifirdan BM25 skorlama ve siralama motoru."""
    def __init__(self, corpus: List[str], k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.corpus = corpus
        self.doc_lens = [len(doc.split()) for doc in corpus]
        self.avgdl = sum(self.doc_lens) / len(corpus) if corpus else 0
        self.N = len(corpus)
        
        self.doc_freqs: List[Dict[str, int]] = []
        self.idf: Dict[str, float] = {}
        
        self._initialize()

    def _tokenize(self, text: str) -> List[str]:
        return re.findall(r'\b\w+\b', text.lower())

    def _initialize(self):
        df_counts: Dict[str, int] = {}
        tokenized_corpus = []

        for doc in self.corpus:
            tokens = self._tokenize(doc)
            tokenized_corpus.append(tokens)
            unique_tokens = set(tokens)
            
            tf = {}
            for token in tokens:
                tf[token] = tf.get(token, 0) + 1
            self.doc_freqs.append(tf)

            for token in unique_tokens:
                df_counts[token] = df_counts.get(token, 0) + 1

        for token, freq in df_counts.items():
            self.idf[token] = math.log(1.0 + (self.N - freq + 0.5) / (freq + 0.5))

    def score(self, query: str) -> List[float]:
        query_tokens = self._tokenize(query)
        scores = [0.0] * self.N

        for idx, doc_tf in enumerate(self.doc_freqs):
            score = 0.0
            doc_len = self.doc_lens[idx]
            
            for token in query_tokens:
                if token not in doc_tf:
                    continue
                
                tf = doc_tf[token]
                idf = self.idf.get(token, 0.0)
                
                numerator = idf * tf * (self.k1 + 1)
                denominator = tf + self.k1 * (1 - self.b + self.b * (doc_len / self.avgdl))
                
                score += numerator / denominator
            
            scores[idx] = score

        return scores

    def retrieve(self, query: str, top_k: int = 3) -> List[Tuple[int, str, float]]:
        scores = self.score(query)
        ranked_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        
        results = []
        for idx in ranked_indices[:top_k]:
            results.append((idx, self.corpus[idx], scores[idx]))
            
        return results
