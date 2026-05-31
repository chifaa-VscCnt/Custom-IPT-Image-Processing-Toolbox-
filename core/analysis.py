import numpy as np

"""Profil de ligne"""
def line_profile(img, x0, y0, x1, y1):
    # Interpolation le long d'une ligne (algorithme de Bresenham simplifié)
    num_points = int(np.hypot(x1-x0, y1-y0))
    xs = np.linspace(x0, x1, num_points).astype(int)
    ys = np.linspace(y0, y1, num_points).astype(int)
    return img[ys, xs]   # valeurs des pixels le long de la ligne



"""Mesure de distance"""
def pixel_distance(p1, p2):
    return np.sqrt((p2[0]-p1[0])**2 + (p2[1]-p1[1])**2)