# LLM RAG Text Chunker & BM25 Retriever Lab

Bu mini lab, LLM Tabanli Bilgi Getirme (RAG - Retrieval-Augmented Generation) sistemlerinin iki temel bilesenini harici kutuphane kullanmadan Python standart kutuphaneleriyle sifirdan gerceklestirir.

## Bilesenler

1. **TextChunker (Kayan Pencere / Sliding Window):**
   - Metinleri belirlenen kelime boyutuna (`chunk_size`) ve ortusme oranina (`chunk_overlap`) gore parcalara boler.
   - Baglam kaybini (context loss) minimize etmek icin parcalar arasinda gecisler saglar.

2. **BM25Retriever (Okapi BM25):**
   - Metin veri tabani uzerinde terim frekansi (TF) ve ters belge frekansi (IDF) hesabi yapar.
   - Harici kütüphanelere ihtiyaç duymadan sorgu ile belgeler arasındaki alakayı matematiksel olarak skorlar.

## Testleri Calistirma

```bash
pytest test_main.py
```
