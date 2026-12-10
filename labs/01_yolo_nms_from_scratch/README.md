# YOLO Non-Maximum Suppression (NMS) & IoU Engine

Bu laboratuvar çalışmasında, sıfırdan Python ile Intersection over Union (IoU) hesaplama ve çok sınıflı Non-Maximum Suppression (NMS) algoritması geliştirilmiştir.

## İçerik
- `BoundingBox` sınıfı: Bir sınırlayıcı kutunun özelliklerini ve IoU hesaplama metodunu içerir.
- `non_maximum_suppression` fonksiyonu: Belirli bir IoU eşik değeri kullanarak, üst üste binen kutuları filtreler.

## Kullanım
1. `BoundingBox` nesneleri oluşturun ve özelliklerini tanımlayın.
2. `non_maximum_suppression` fonksiyonunu çağırarak, kutuları filtreleyin.

## Testler
Testler `pytest` kullanılarak yazılmıştır. Fonksiyonların doğru çalıştığını doğrulamak için birim testleri içerir.
