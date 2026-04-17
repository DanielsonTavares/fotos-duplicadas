import os
import pytest
from PIL import Image
from hashing import calculate_phash

@pytest.fixture
def temp_img_dir(tmp_path):
    return tmp_path

def create_image(path, color=(255, 0, 0), size=(100, 100)):
    img = Image.new('RGB', size, color=color)
    img.save(path)

def test_calculate_phash_valid_image(temp_img_dir):
    path = str(temp_img_dir / "test.jpg")
    create_image(path)
    
    hash_val = calculate_phash(path)
    assert hash_val is not None
    assert hasattr(hash_val, 'hash')

def test_calculate_phash_different_resolutions(temp_img_dir):
    path1 = str(temp_img_dir / "res1.jpg")
    path2 = str(temp_img_dir / "res2.jpg")
    
    create_image(path1, size=(100, 100))
    create_image(path2, size=(200, 200))
    
    hash1 = calculate_phash(path1)
    hash2 = calculate_phash(path2)
    
    # Perceptual hashes of the same color image should be identical or very close
    assert hash1 - hash2 <= 2

def test_calculate_phash_invalid_file(temp_img_dir):
    path = str(temp_img_dir / "not_an_image.jpg")
    with open(path, "w") as f:
        f.write("This is not an image")
    
    # Should return None due to try-except in hashing.py
    assert calculate_phash(path) is None

def test_calculate_phash_different_colors(temp_img_dir):
    path1 = str(temp_img_dir / "pattern1.jpg")
    path2 = str(temp_img_dir / "pattern2.jpg")
    
    # Create a simple pattern for image 1 (top half red, bottom half blue)
    img1 = Image.new('RGB', (100, 100), color=(0, 0, 255))
    for x in range(100):
        for y in range(50):
            img1.putpixel((x, y), (255, 0, 0))
    img1.save(path1)
    
    # Create a different pattern for image 2 (left half red, right half blue)
    img2 = Image.new('RGB', (100, 100), color=(0, 0, 255))
    for x in range(50):
        for y in range(100):
            img2.putpixel((x, y), (255, 0, 0))
    img2.save(path2)
    
    hash1 = calculate_phash(path1)
    hash2 = calculate_phash(path2)
    
    # These should be visually different enough to have a distance > 0
    assert hash1 - hash2 > 0

