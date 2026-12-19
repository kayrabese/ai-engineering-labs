# SQL Window Functions Anomaly Detector

Bu mini lab, SQLite veritabani uzerinde gelismis Pencere Fonksiyonlari (`Window Functions`) kullanarak endustriyel sensor verilerinde anomali tespiti gerceklestirir.

## Teknik Ozellikler
- **Standart Kutuphaneler:** Harici bagimlilik gerektirmez, yalnizca Python 3.11 `sqlite3` modulu kullanir.
- **Pencere Fonksiyonlari:** `AVG() OVER (PARTITION BY ... ROWS BETWEEN ...)` ve `LAG()` kullanarak zaman serisi uzerinde hareketli istatistikler uretir.
- **Test Edilebilirlik:** `pytest` ile tam uyumlu, bellek ici (`:memory:`) veritabani uzerinden hizli birim testleri sunar.
