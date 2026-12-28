# Edge AI FPS & P95/P99 Latency Profiler

Bu mini lab, NVIDIA Jetson Orin/Nano gibi uc (edge) cihazlar uzerinde calisan yapay zeka cikarimlarinin performansini (gecikme yuzdelikleri, FPS ve SLA ihlalleri) izlemek ve raporlamak icin gelistirilmis uretim kalitesinde bir profiler moduludur.

## Teknik Ozet
- **Gecikme Yuzdelikleri (Percentiles):** Sistem kararligini olcmek icin P50 (medyan), P95 ve P99 degerlerini dogrusal interpolasyon ile hassas bir sekilde hesaplar.
- **SLA Ikaz Mekanizmasi:** Belirlenen esik degerini (orn. 33.3 ms = 30 FPS siniri) asan cikarimlari tespit ederek ihlal oranini yuzde olarak raporlar.
- **Sifir Bagimlilik:** Sadece Python 3.11 standart kutuphanelerini (`time`, `dataclasses`, `statistics`) kullanir.

## Calistirma ve Test
Birim testlerini calistirmak icin:
```bash
pytest test_main.py
```
