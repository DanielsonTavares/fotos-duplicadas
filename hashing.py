from PIL import Image
import imagehash

def calculate_phash(image_path):
    try:
        with Image.open(image_path) as img:
            return imagehash.phash(img)
    except Exception as e:
        print(f"Error hashing {image_path}: {e}")
        return None
