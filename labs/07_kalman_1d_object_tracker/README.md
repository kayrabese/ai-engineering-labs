# 1D Kalman Filtresi ile Nesne Takibi (Object Tracking)

Bu mini lab, bilgisayarli goru (computer vision) sistemlerinde gurultulu koordinat verilerini yumusatmak ve nesnenin sonraki konumunu tahmin etmek amaciyla tasarlanmis sifirdan yazilmis bir **1D Kalman Filtresi** uygulamasidir.

## Teknik Ozet
- **Predict (Tahmin):** Fiziksel model kullanarak bir sonraki konum ve hiz kestirilir.
- **Update (Guncelleme):** Sensor/Kamera olcumu ile tahmin harmanlanarak en uygun durum (state) hesaplanir.
- Harici kutuphane kullanilmamistir, yalnizca Python 3.11 standart kutuphanesi (`dataclasses`, vb.) ve testler icin `pytest` kullanilmistir.

## Calistirma ve Test

```bash
# Testleri calistirmak icin:
pytest test_main.py
```
