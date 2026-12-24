import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pytest
from main import TextChunker, BM25Retriever

def test_text_chunker_sliding_window():
    chunker = TextChunker(chunk_size=4, chunk_overlap=1)
    text = "bir iki uc dort bes alti"
    chunks = chunker.chunk(text)
    
    assert len(chunks) == 2
    assert chunks[0] == "bir iki uc dort"
    assert chunks[1] == "dort bes alti"

def test_text_chunker_validation():
    with pytest.raises(ValueError):
        TextChunker(chunk_size=0)
    with pytest.raises(ValueError):
        TextChunker(chunk_size=10, chunk_overlap=10)

def test_bm25_retrieval():
    corpus = [
        "Yapay zeka ve dogal dil isleme gunumuzde cok populer.",
        "Python programlama dili veri bilimi icin vazgecilmezdir.",
        "Dogal dil isleme sistemleri metinleri anlamlandirmaya calisir."
    ]
    retriever = BM25Retriever(corpus)
    results = retriever.retrieve("dogal dil isleme", top_k=2)
    
    assert len(results) == 2
    top_doc_idx = results[0][0]
    assert top_doc_idx in [0, 2]
    assert results[0][2] > 0.0
