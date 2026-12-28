# 2D Convolution & Sobel Edge Detector (Pure Python)

## Teknik Ozet
Bu lab calismasi, harici kutuphane (NumPy, Pillow vb.) kullanmaksizin goruntu isleme temellerinden olan **2D Matris Konvolusyonu** ve **Sobel Kenar Tespit Filtresi**'nin saf Python ile gerceklestirilmesini saglar.

## Temel Bilesenler
1. **`convolve_2d`**: Verilen bir 2D matrise (goruntu) yine 2D bir kernel uygular. Tasma (padding) durumlarini cozmek icin *edge replication* stratejisini benimser.
2. **`sobel_edge_detector`**: Yatay ($G_x$) ve dikey ($G_y$) Sobel filtrelerini uygulayarak gradyan bilesenlerini hesaplar ve oklid mesafesi ile kenar siddeti matrisini (`magnitude`) uretir.

## Mulakat Notlari
- **Padding Stratejisi**: Goruntu sinirlarinda konvolusyon yaparken kernel tasmasini onlemek adina en yakin piksel degeri tekrarlanmistir (`edge replication`).
- **Saf Python Performansi**: Nested donguler kullanildigi icin buyuk matrislerde yavas calisabilir; ancak algoritmanin matematiksel mantigini ve matris indeksleme sinirlarini anlamak icin mukemmel bir referanstir.
- **Test Edilebilirlik**: `pytest` ile dogrudan matris karsilastirmalari yapilarak matematiksel dogruluk guvence altina alinmistir.
