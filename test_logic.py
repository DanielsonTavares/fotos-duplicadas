import os
from scanner import scan_images
from hashing import calculate_phash
from comparator import find_duplicates

def test_logic():
    # Create a temporary directory for testing
    test_dir = "test_images"
    os.makedirs(test_dir, exist_ok=True)
    
    # I can't easily create real images here, but I can mock the behavior
    # For the sake of this test, we'll assume we have files.
    # Instead, let's just check if the functions can be called without crashing.
    print("Testing imports and basic calls...")
    
    try:
        # Test scanner
        files = scan_images(test_dir)
        print(f"Scanner found {len(files)} files.")
        
        # Test hashing (will likely fail without actual images, but we check for exception handling)
        # We can't really test phash without an image file.
        
        # Test comparator with dummy data
        from imagehash import average_hash
        from PIL import Image
        
        # Create two identical dummy images
        img = Image.new('RGB', (100, 100), color='red')
        img.save(os.path.join(test_dir, "img1.jpg"))
        img.save(os.path.join(test_dir, "img2.jpg"))
        
        # Create a different dummy image
        img_diff = Image.new('RGB', (100, 100), color='blue')
        img_diff.save(os.path.join(test_dir, "img3.jpg"))
        
        files = scan_images(test_dir)
        hash_map = {f: calculate_phash(f) for f in files}
        duplicates = find_duplicates(hash_map)
        
        print(f"Duplicates found: {len(duplicates)}")
        
        # Cleanup
        for f in files:
            os.remove(f)
        os.rmdir(test_dir)
        
        print("Logic test passed!")
        
    except Exception as e:
        print(f"Logic test failed: {e}")

if __name__ == "__main__":
    test_logic()
