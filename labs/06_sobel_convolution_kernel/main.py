"""
Lab ID: 06_sobel_convolution_kernel
Kategori: Image Processing
Aciklama: Harici kutuphane olmadan 2D matris konvolusyonu ve Sobel kenar tespit filtresinin saf Python implementasyonu.
"""

from typing import List, Tuple


def create_matrix(rows: int, cols: int, fill_value: float = 0.0) -> List[List[float]]:
    """Belirtilen boyutlarda 2D matris olusturur."""
    return [[fill_value for _ in range(cols)] for _ in range(rows)]


def convolve_2d(image: List[List[float]], kernel: List[List[float]]) -> List[List[float]]:
    """
    2D matris uzerinde verilen kernel ile konvolusyon islemi yapar.
    Kenar tasmalari (padding) icin 'edge replication' stratejisi kullanir.
    """
    img_h = len(image)
    if img_h == 0:
        return []
    img_w = len(image[0])
    
    k_h = len(kernel)
    k_w = len(kernel[0])
    
    pad_h = k_h // 2
    pad_w = k_w // 2
    
    # Padding uygula (Edge replication)
    padded_h = img_h + 2 * pad_h
    padded_w = img_w + 2 * pad_w
    padded = create_matrix(padded_h, padded_w)
    
    for r in range(padded_h):
        src_r = max(0, min(r - pad_h, img_h - 1))
        for c in range(padded_w):
            src_c = max(0, min(c - pad_w, img_w - 1))
            padded[r][c] = image[src_r][src_c]
            
    # Konvolusyon uygula
    output = create_matrix(img_h, img_w)
    for r in range(img_h):
        for c in range(img_w):
            val = 0.0
            for kr in range(k_h):
                for kc in range(k_w):
                    val += padded[r + kr][c + kc] * kernel[kr][kc]
            output[r][c] = val
            
    return output


def sobel_edge_detector(image: List[List[float]]) -> Tuple[List[List[float]], List[List[float]], List[List[float]]]:
    """
    Sobel kenar tespit filtresini uygular.
    Gx (Yatay Gradyan), Gy (Dikey Gradyan) ve Magnitude (Kenar Siddeti) matrislerini dondurur.
    """
    sobel_x = [
        [-1.0, 0.0, 1.0],
        [-2.0, 0.0, 2.0],
        [-1.0, 0.0, 1.0]
    ]
    
    sobel_y = [
        [-1.0, -2.0, -1.0],
        [ 0.0,  0.0,  0.0],
        [ 1.0,  2.0,  1.0]
    ]
    
    gx = convolve_2d(image, sobel_x)
    gy = convolve_2d(image, sobel_y)
    
    img_h = len(image)
    img_w = len(image[0]) if img_h > 0 else 0
    magnitude = create_matrix(img_h, img_w)
    
    for r in range(img_h):
        for c in range(img_w):
            val_x = gx[r][c]
            val_y = gy[r][c]
            magnitude[r][c] = (val_x ** 2 + val_y ** 2) ** 0.5
            
    return gx, gy, magnitude
