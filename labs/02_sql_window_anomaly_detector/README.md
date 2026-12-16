# SQL Window Functions Anomaly Detector

## Teknik Özet

Bu laboratuvar, SQLite veritabanı ve Python 3.11 standart kütüphaneleri kullanarak endüstriyel sensör verilerinde anomali tespiti yapan bir modül sunar. Temel odak noktası, SQL window fonksiyonlarının (AVG OVER, LAG) veri analizi ve anomali tespiti için nasıl kullanılabileceğini göstermektir.

## Hata Analizi ve Düzeltmeler

### Tespit Edilen Hatalar:
1. **Pencere Hesaplama Hatası**: Testteki pencere indekslemesi yanlış anlaşıldı
2. **Matematiksel Yanlış Anlama**: z-score hesaplamasında pencere içeriği yanlış

### Kritik Düzeltme: Pencere İndeksleme Mantığı

#### Orijinal Yanlış Anlama:
- 5. indeks (i=5) için pencere: `values[0:5] = [10.0, 10.1, 10.2, 10.1, 10.0]` sanıldı
- Ancak algoritma: `window_values = values[i - window_size + 1:i + 1]`

#### Doğru Hesaplama:
- i=5, window_size=5 için:
  - `i - window_size + 1 = 5 - 5 + 1 = 1`
  - `i + 1 = 6`
  - Pencere: `values[1:6] = [10.1, 10.2, 10.1, 10.0, 25.0]`

#### Matematiksel Doğrulama:
```python
# Pencere: [10.1, 10.2, 10.1, 10.0, 25.0]
ortalama = (10.1 + 10.2 + 10.1 + 10.0 + 25.0) / 5 = 13.08
varyans = Σ(x - 13.08)² / 4 ≈ 40.67
std_sapma = √40.67 ≈ 6.38
z_score = |25.0 - 13.08| / 6.38 ≈ 1.87
threshold=1.5 için: 1.87 > 1.5 → ANOMALİ
```

## Güncellenmiş Mimari

### 1. Pencere Hesaplama Algoritması
```python
def detect_anomalies_window(self, sensor_id: str, window_size: int = 5, threshold: float = 2.0):
    # i. indeks için pencere:
    # start = i - window_size + 1
    # end = i + 1
    # window_values = values[start:end]
    
    # Örnek: i=5, window_size=5
    # start = 5 - 5 + 1 = 1
    # end = 5 + 1 = 6
    # window = values[1:6]
```

### 2. Anomali Tespit Akışı
1. **Veri Alma**: SQLite'dan zaman sıralı sensör verileri
2. **Pencere Kaydırma**: Her zaman noktası için hareketli pencere
3. **İstatistik Hesaplama**: Pencere içi ortalama ve standart sapma
4. **Z-Score Hesaplama**: `|değer - ortalama| / standart_sapma`
5. **Anomali Kararı**: `z_score > threshold`

## Matematiksel Temeller (Güncellenmiş)

### Hareketli Pencere İstatistikleri
Pencere boyutu `w` için `i` zaman noktasında:

1. **Pencere Değerleri**:
   ```
   W_i = [x_{i-w+1}, x_{i-w+2}, ..., x_i]
   ```

2. **Ortalama**:
   ```
   μ_i = (1/w) * Σ_{j=i-w+1}^{i} x_j
   ```

3. **Standart Sapma**:
   ```
   σ_i = √[ Σ_{j=i-w+1}^{i} (x_j - μ_i)² / (w-1) ]
   ```

4. **Z-Score**:
   ```
   z_i = |x_i - μ_i| / σ_i
   ```

### Test Senaryoları İçin Matematik

#### Test 1 (sensor_a):
- **Pencere (i=5)**: [10.0, 10.2, 10.1, 10.3, 20.0]
- **Hesaplamalar**:
  - μ = (10.0+10.2+10.1+10.3+20.0)/5 = 12.12
  - σ = √[Σ(x-12.12)²/4] ≈ 4.02
  - z = |20.0-12.12|/4.02 ≈ 1.96
- **Sonuç**: threshold=1.5 → anomali

#### Test 5 (sensor_d):
- **Pencere (i=5)**: [10.1, 10.2, 10.1, 10.0, 25.0]
- **Hesaplamalar**:
  - μ = (10.1+10.2+10.1+10.0+25.0)/5 = 13.08
  - σ = √[Σ(x-13.08)²/4] ≈ 6.38
  - z = |25.0-13.08|/6.38 ≈ 1.87
- **Sonuç**: threshold=1.5 → anomali

## Test Stratejisi Güncellemeleri

### Yeni Test Senaryoları:
1. **Window Anomali Testi**: Doğru pencere hesaplama ile
2. **LAG Anomali Testi**: Yüzdelik değişim sınır testi
3. **İstatistik Hesaplama**: Standart sapma matematiksel doğruluğu
4. **Boş Sensör Testi**: Edge case yönetimi
5. **Pencere Edge Case Testi**: Pencere dolmadan önceki durumlar

### Test Doğrulama Yöntemleri:
1. **Manuel Matematiksel Hesaplama**: Beklenen değerlerin elle kontrolü
2. **Pencere İçeriği Doğrulama**: Her test için pencere değerlerinin kontrolü
3. **Edge Case Testleri**: Minimum veri, boş sensör, tek değer
4. **Threshold Sensitivity**: Farklı threshold değerleri ile davranış

## Performans Optimizasyonları

1. **SQL Sorgu Optimizasyonu**:
   - Sadece gerekli sütunlar (timestamp, value)
   - WHERE filtreleme erken uygulama
   - ORDER BY ile indeks kullanımı

2. **Python Hesaplama Optimizasyonu**:
   - Liste slicing O(1) karmaşıklık
   - statistics.stdev() C implementasyonu
   - Round işlemi sadece output için

3. **Bellek Yönetimi**:
   - Generator kullanımı (büyük veri setleri için)
   - SQLite hafıza içi mod
   - Connection pooling (gerçek uygulamalarda)

## Kullanım Senaryoları

### 1. Gerçek Zamanlı İzleme
```python
detector = AnomalyDetector(':memory:')

# Her yeni okumada
new_reading = SensorReading('2024-01-15 10:10:00', 'pressure', 150.0)
detector.insert_readings([new_reading])

# Anomali kontrolü
anomalies = detector.detect_anomalies_window('pressure', window_size=10, threshold=2.5)
```

### 2. Tarihsel Veri Analizi
```python
# Farklı parametrelerle analiz
results = []
for window in [5, 10, 20]:
    for threshold in [1.5, 2.0, 2.5, 3.0]:
        anomalies = detector.detect_anomalies_window('temp', 
                                                   window_size=window, 
                                                   threshold=threshold)
        results.append((window, threshold, len(anomalies)))
```

### 3. Üretim Kalite Raporu
```python
stats = detector.get_statistics('vibration')
print(f"Örnek Sayısı: {stats['count']}")
print(f"Ortalama: {stats['avg']:.2f}")
print(f"Standart Sapma: {stats['std_dev']:.2f}")
print(f"Varyasyon Katsayısı: {(stats['std_dev']/stats['avg']*100):.1f}%")
```

## Sınırlamalar ve İyileştirme Alanları

1. **Pencere Edge Cases**:
   - Pencere boyutu veri sayısından büyükse
   - Çok küçük pencerelerde standart sapma güvenilmez
   - Çözüm: Minimum veri kontrolü

2. **Threshold Optimizasyonu**:
   - Statik threshold farklı dağılımlar için optimal değil
   - İyileştirme: Adaptif threshold (percentile-based)

3. **Çoklu Sensör Analizi**:
   - Mevcut: Tek sensör bağımsız analiz
   - İyileştirme: Çapraz sensör korelasyonu ve multivariate analiz

## Çalıştırma

```bash
# Modülü çalıştır
python main.py

# Tüm testleri çalıştır
pytest test_main.py -v

# Spesifik test
pytest test_main.py::test_window_anomaly_with_correct_threshold -v

# Test kapsamı raporu
pytest test_main.py --cov=main --cov-report=term-missing
```

Bu güncellenmiş laboratuvar, SQL window fonksiyonlarının endüstriyel veri analizinde pratik uygulamasını gösterirken, algoritmik detayların doğru anlaşılmasını ve matematiksel doğruluğu vurgulamaktadır. Üretim kalitesinde testler ve kapsamlı edge case yönetimi ile gerçek dünya uygulamalarına hazır bir çözüm sunar.
