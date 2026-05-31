import numpy as np


"""Contraste & Luminosité"""
def adjust_contrast_brightness(img, alpha=1.0, beta=0.0):
    result = alpha * img + beta
    return np.clip(result, 0, 255)

"""
alpha > 1 → plus de contraste
beta > 0 → plus lumineux
"""


"""Égalisation d'histogramme"""
def histogram_equalization(img):
    img_int = img.astype(np.uint8)
    hist, _ = np.histogram(img_int.flatten(), bins=256, range=(0, 255))
    
    cdf = hist.cumsum()
    cdf_min = cdf[cdf > 0].min()
    N = img_int.size
    
    # Formule d'égalisation
    lut = np.round((cdf - cdf_min) / (N - cdf_min) * 255).astype(np.uint8)
    return lut[img_int].astype(np.float64)

"""
Algorithme en 3 sous-étapes :

Calculer l'histogramme H[k] (256 niveaux)
Calculer la CDF (histogramme cumulé)
Normaliser la CDF → table de mapping
"""


"""Seuillage par méthode d'Otsu"""
def otsu_threshold(img):
    img_int = img.astype(np.uint8)
    hist, _ = np.histogram(img_int.flatten(), bins=256, range=(0, 256))
    hist = hist / hist.sum()  # probabilités

    best_t, best_var = 0, 0
    for t in range(1, 256):
        w0 = hist[:t].sum()
        w1 = hist[t:].sum()
        if w0 == 0 or w1 == 0:
            continue
        mu0 = (np.arange(t) * hist[:t]).sum() / w0
        mu1 = (np.arange(t, 256) * hist[t:]).sum() / w1
        var_inter = w0 * w1 * (mu0 - mu1)**2
        if var_inter > best_var:
            best_var, best_t = var_inter, t

    binary = (img >= best_t).astype(np.float64) * 255
    return binary, best_t

"""Algorithme d'Otsu : 
trouver le seuil T qui minimise la variance intra-classe 
(= maximise la variance inter-classes).
"""