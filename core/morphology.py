import numpy as np


"""Érosion & Dilatation"""
def erode(img_bin, struct_elem):
    # img_bin : image binaire (0 ou 1)
    H, W = img_bin.shape
    kH, kW = struct_elem.shape
    pH, pW = kH//2, kW//2
    padded = np.pad(img_bin, ((pH,pH),(pW,pW)), mode='constant', constant_values=1)
    output = np.zeros_like(img_bin)
    for i in range(H):
        for j in range(W):
            region = padded[i:i+kH, j:j+kW]
            output[i,j] = 1 if np.all(region[struct_elem==1] == 1) else 0
    return output

def dilate(img_bin, struct_elem):
    H, W = img_bin.shape
    kH, kW = struct_elem.shape
    pH, pW = kH//2, kW//2
    padded = np.pad(img_bin, ((pH,pH),(pW,pW)), mode='constant', constant_values=0)
    output = np.zeros_like(img_bin)
    for i in range(H):
        for j in range(W):
            region = padded[i:i+kH, j:j+kW]
            output[i,j] = 1 if np.any(region[struct_elem==1] == 1) else 0
    return output




"""Ouverture & Fermeture"""
def opening(img_bin, se):
    return dilate(erode(img_bin, se), se)   # érosion PUIS dilatation

def closing(img_bin, se):
    return erode(dilate(img_bin, se), se)   # dilatation PUIS érosion



"""Squelettisation (Zhang-Suen)"""

def zhang_suen(img_bin):
    # img_bin : valeurs 0 et 1
    skeleton = img_bin.copy().astype(np.uint8)
    
    def neighbors(x, y, img):
        # P2..P9 dans l'ordre classique (8-voisinage)
        return [img[x-1,y], img[x-1,y+1], img[x,y+1], img[x+1,y+1],
                img[x+1,y], img[x+1,y-1], img[x,y-1], img[x-1,y-1]]
    
    def transitions(n):
        return sum((n[i]==0 and n[(i+1)%8]==1) for i in range(8))
    
    changed = True
    while changed:
        changed = False
        for step in [1, 2]:
            to_remove = []
            for i in range(1, skeleton.shape[0]-1):
                for j in range(1, skeleton.shape[1]-1):
                    if skeleton[i,j] != 1: continue
                    n = neighbors(i, j, skeleton)
                    S = sum(n)
                    T = transitions(n)
                    if not (2 <= S <= 6): continue
                    if T != 1: continue
                    if step == 1:
                        if n[0]*n[2]*n[4] != 0: continue
                        if n[2]*n[4]*n[6] != 0: continue
                    else:
                        if n[0]*n[2]*n[6] != 0: continue
                        if n[0]*n[4]*n[6] != 0: continue
                    to_remove.append((i,j))
            for (i,j) in to_remove:
                skeleton[i,j] = 0
                changed = True
    return skeleton