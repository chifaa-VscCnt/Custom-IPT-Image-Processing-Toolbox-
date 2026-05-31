from PIL import Image
import numpy as np

def load_image(path):
    img = Image.open(path).convert("RGB")
    return np.array(img, dtype=np.float64)  # shape: (H, W, 3)

def to_grayscale(img_array):
    # Formule standard : 0.299R + 0.587G + 0.114B
    return 0.299*img_array[:,:,0] + 0.587*img_array[:,:,1] + 0.114*img_array[:,:,2]

def save_image(array, path):
    clipped = np.clip(array, 0, 255).astype(np.uint8)
    Image.fromarray(clipped).save(path)