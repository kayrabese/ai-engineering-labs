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
*İlk otomatik lab Pull Request'i bekleniyor...*
