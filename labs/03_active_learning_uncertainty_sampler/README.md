# Active Learning Uncertainty Sampler Mini Lab

## Teknik Ozet
Bu mini lab, makine ogrenmesi boru hatlarinda (pipelines) veri etiketleme maliyetlerini optimize etmek icin **Active Learning (Aktif Ogrenme)** stratejilerinden biri olan **Uncertainty Sampling (Belirsizlik Orneklemesi)** yontemini uygular.

### Temel Metrikler:
1. **Shannon Entropy (Shannon Entropisi):** Sinif olasilik dagiliminin belirsizligini olcer. Yuksek entropi, modelin siniflar arasinda kararsiz oldugunu gosterir.
2. **Margin Sampling:** En yuksek iki olasilik arasindaki farki (margin) baz alarak modelin karar sinirina en yakin ornekleri tespit eder.

Mulkakatlarda bu modul; veri kitlediginde ($cost-sensitive$) hangi orneklerin insan etiketleyicilere gonderilmesi gerektigini model guven skoru uzerinden dinamik olarak secen kritik bir bilesen olarak anlatilabilir.

## Calistirma ve Test

Modulu test etmek icin asagidaki komutu calistirabilirsiniz:
```bash
pytest test_main.py
```
