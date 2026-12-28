"""
Lab ID: 06_sobel_convolution_kernel
Birim Testleri
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from main import convolve_2d, sobel_edge_detector


def test_convolution_identity():
    """Identity kernel ile konvolusyonun goruntuyu degistirmedigini test eder."""
    image = [
        [1.0, 2.0, 3.0],
        [4.0, 5.0, 6.0],
        [7.0, 8.0, 9.0]
    ]
    identity_kernel = [
        [0.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
        [0.0, 0.0, 0.0]
    ]
    
    result = convolve_2d(image, identity_kernel)
    
    for r in range(3):
        for c in range(3):
            assert result[r][c] == image[r][c]


def test_sobel_edge_vertical_step():
    """Dikey bir kenar gecisindeki Sobel gradyanlarini ve siddetini test eder."""
    image = [
        [0.0, 0.0, 255.0, 255.0],
        [0.0, 0.0, 255.0, 255.0],
        [0.0, 0.0, 255.0, 255.0]
    ]
    
    gx, gy, mag = sobel_edge_detector(image)
    
    assert mag[1][1] > 0.0
    assert mag[1][2] > 0.0


def test_convolution_custom_weights():
    """Sabit bir matris ile ozel agirlikli kernel konvolusyonunu test eder."""
    image = [
        [1.0, 1.0, 1.0],
        [1.0, 1.0, 1.0],
        [1.0, 1.0, 1.0]
    ]
    kernel = [
        [1.0, 1.0, 1.0],
        [1.0, 1.0, 1.0],
        [1.0, 1.0, 1.0]
    ]
    
    result = convolve_2d(image, kernel)
    
    assert result[1][1] == 9.0
