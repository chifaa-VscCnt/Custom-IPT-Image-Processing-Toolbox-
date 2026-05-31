import numpy as np


"""Convolution 2D générique"""
def convolve2d(img, kernel):
    H, W = img.shape
    kH, kW = kernel.shape
    pH, pW = kH // 2, kW // 2

    # Zero-padding
    padded = np.pad(img, ((pH, pH), (pW, pW)), mode='reflect')
    output = np.zeros_like(img)

    for i in range(H):
        for j in range(W):
            region = padded[i:i+kH, j:j+kW]
            output[i, j] = np.sum(region * kernel)

    return output




"""Filtres de lissage"""
def mean_filter(img, k=3):
    kernel = np.ones((k, k)) / (k * k)
    return convolve2d(img, kernel)

def gaussian_filter(img, k=3, sigma=1.0):
    ax = np.arange(-(k//2), k//2 + 1)
    xx, yy = np.meshgrid(ax, ax)
    kernel = np.exp(-(xx**2 + yy**2) / (2 * sigma**2))
    kernel /= kernel.sum()
    return convolve2d(img, kernel)

def median_filter(img, k=3):
    # Median ne se fait pas par convolution → implémentation directe
    H, W = img.shape
    p = k // 2
    padded = np.pad(img, p, mode='reflect')
    output = np.zeros_like(img)
    for i in range(H):
        for j in range(W):
            output[i, j] = np.median(padded[i:i+k, j:j+k])
    return output




"""Détection de contours"""
def sobel(img):
    Kx = np.array([[-1,0,1],[-2,0,2],[-1,0,1]], dtype=np.float64)
    Ky = np.array([[-1,-2,-1],[0,0,0],[1,2,1]], dtype=np.float64)
    Gx = convolve2d(img, Kx)
    Gy = convolve2d(img, Ky)
    return np.sqrt(Gx**2 + Gy**2)

def prewitt(img):
    Kx = np.array([[-1,0,1],[-1,0,1],[-1,0,1]], dtype=np.float64)
    Ky = np.array([[-1,-1,-1],[0,0,0],[1,1,1]], dtype=np.float64)
    return np.sqrt(convolve2d(img, Kx)**2 + convolve2d(img, Ky)**2)

def laplacian(img):
    K = np.array([[0,1,0],[1,-4,1],[0,1,0]], dtype=np.float64)
    return np.abs(convolve2d(img, K))



"""Unsharp Masking (netteté)"""
def unsharp_mask(img, k=3, sigma=1.0, strength=1.5):
    blurred = gaussian_filter(img, k, sigma)
    mask = img - blurred                  # détails
    sharpened = img + strength * mask     # accentuation
    return np.clip(sharpened, 0, 255)