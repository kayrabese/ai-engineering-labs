# 🧪 AI Engineering Labs (Automated CI & PR Pipeline)

Bilgisayarlı görü (YOLO/OpenCV), makine öğrenmesi, SQL veri analitiği, NLP/LLM ve Edge AI konularında modüler Python uygulamalarını ve birim testlerini barındıran mühendislik laboratuvarı.

## ⚙️ Otomasyon Mimarisi
Bu repo, kendi kendini besleyen **test onaylı bir AI geliştirme hattı (Automated Lab Pipeline)** ile yönetilir:
1. **`backlog.json`** içindeki sıradaki mühendislik konusu seçilir.
2. **GitHub Actions + OpenRouter LLM API** ile temiz Python modülü, dokümantasyon ve `pytest` birim testleri üretilir.
3. Üretilen kod izole ortamda `pytest` ile test edilir — **testten geçmeyen kod repoya giremez**.
4. Testi geçen modül doğrudan `main`'e atılmaz; yeni bir branch üzerinde **Pull Request (PR)** açılır ve manuel kod incelemesi (Code Review) sonrası birleştirilir.

## 📂 Tamamlanan Lablar
<!-- LABS_LIST -->
- **[1D Kalman Filter for Object Tracking](./labs/07_kalman_1d_object_tracker/)** `Computer Vision / Tracking` — Video karelerindeki gurultulu nesne koordinatlarini yumusatan ve bir sonraki konumu tahmin eden 1D Kalman Filtresi.
- **[2D Convolution & Sobel Edge Detector](./labs/06_sobel_convolution_kernel/)** `Image Processing` — Harici kutuphane olmadan 2D matris konvolusyonu ve Sobel kenar tespit filtresinin saf Python implementasyonu.
- **[Edge AI FPS & P95/P99 Latency Profiler](./labs/05_edge_latency_fps_profiler/)** `Edge AI / NVIDIA Jetson` — Jetson Orin/Nano benzeri uc cihazlar icin cikarim gecikmelerini (P50, P95, P99), FPS kararligini ve SLA ihlallerini analiz eden arac.
- **[LLM RAG Text Chunker & BM25 Retriever](./labs/04_rag_chunker_and_bm25/)** `NLP / LLM` — LLM RAG sistemleri icin ortusmeli metin parcalayici (sliding-window chunker) ve sifirdan BM25 belge siralama motoru.
- **[Active Learning Uncertainty Sampler](./labs/03_active_learning_uncertainty_sampler/)** `Data Labeling / ML` — Veri etiketleme maliyetini dusurmek icin Shannon Entropy ve Margin Sampling ile en belirsiz ornekleri secen Active Learning modulu.
- **[SQL Window Functions Anomaly Detector](./labs/02_sql_window_anomaly_detector/)** `SQL / Data Analytics` — SQLite Window Functions (AVG OVER, LAG) kullanarak endustriyel sensor ve uretim verisinde anomali tespiti yapan Python/SQL modulu.
- **[YOLO Non-Maximum Suppression (NMS) & IoU Engine](./labs/01_yolo_nms_from_scratch/)** `Computer Vision / YOLO` — Sifirdan Python ile IoU (Intersection over Union) hesaplama ve cok sinifli Non-Maximum Suppression (NMS) algoritmasi.

