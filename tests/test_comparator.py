import pytest
import json
from comparator import find_duplicates, percent_to_threshold
from imagehash import ImageHash
import numpy as np
import os
 
@pytest.fixture
def mock_config(tmp_path, monkeypatch):
    config = {
        "similarity_threshold": 5,
        "default_move_folder": "backup"
    }
    config_file = tmp_path / "config.json"
    config_file.write_text(json.dumps(config))
    
    import builtins
    original_open = builtins.open
    
    def mock_open(file, *args, **kwargs):
        if file == 'config.json':
            return original_open(str(config_file), 'r')
        return original_open(file, *args, **kwargs)
    
    monkeypatch.setattr(builtins, "open", mock_open)
    return config
 
def test_percent_to_threshold():
    assert percent_to_threshold(100) == 0
    assert percent_to_threshold(0) == 64
    assert percent_to_threshold(50) == 32
    assert percent_to_threshold(92.1875) == 5 # Exact for 5/64
 
def test_find_duplicates_identical(mock_config):
    # Create fixed bit patterns for hashes
    bits1 = np.zeros((8, 8), dtype=bool)
    bits2 = np.ones((8, 8), dtype=bool)
    
    h1 = ImageHash(bits1)
    h2 = ImageHash(bits2)
    
    hash_map = {
        "img1.jpg": h1,
        "img2.jpg": h1, # Identical to 1
        "img3.jpg": h2, # Different from 1
    }
    
    duplicates = find_duplicates(hash_map)
    
    assert len(duplicates) == 1
    key = list(duplicates.keys())[0]
    assert len(duplicates[key]) == 2
    assert key in ["img1.jpg", "img2.jpg"]
 
def test_find_duplicates_similar(mock_config):
    bits1 = np.zeros((8, 8), dtype=bool)
    bits2 = np.zeros((8, 8), dtype=bool)
    bits2[0, 0] = True # distance = 1
    
    h1 = ImageHash(bits1)
    h2 = ImageHash(bits2)
    
    hash_map = {
        "img1.jpg": h1,
        "img2.jpg": h2
    }
    
    duplicates = find_duplicates(hash_map)
    assert len(duplicates) == 1
 
def test_find_duplicates_no_duplicates(mock_config):
    bits1 = np.zeros((8, 8), dtype=bool)
    bits2 = np.ones((8, 8), dtype=bool) # distance = 64
    
    h1 = ImageHash(bits1)
    h2 = ImageHash(bits2)
    
    hash_map = {
        "img1.jpg": h1,
        "img2.jpg": h2
    }
    
    duplicates = find_duplicates(hash_map)
    assert len(duplicates) == 0
 
def test_find_duplicates_custom_threshold():
    bits1 = np.zeros((8, 8), dtype=bool)
    bits2 = np.zeros((8, 8), dtype=bool)
    bits2[0, 0] = True
    bits2[0, 1] = True
    bits2[0, 2] = True
    # distance = 3
    
    h1 = ImageHash(bits1)
    h2 = ImageHash(bits2)
    
    hash_map = {"img1.jpg": h1, "img2.jpg": h2}
    
    # Should NOT find with threshold 2
    assert len(find_duplicates(hash_map, threshold=2)) == 0
    # Should find with threshold 3
    assert len(find_duplicates(hash_map, threshold=3)) == 1
    # Should find with threshold 64
    assert len(find_duplicates(hash_map, threshold=64)) == 1
 
def test_find_duplicates_strict_threshold(mock_config):
    bits1 = np.zeros((8, 8), dtype=bool)
    bits2 = np.zeros((8, 8), dtype=bool)
    bits2[0, 0] = True # distance = 1
    
    h1 = ImageHash(bits1)
    h2 = ImageHash(bits2)
    
    hash_map = {"img1.jpg": h1, "img2.jpg": h2}
    
    # Threshold 0 means only exact matches
    assert len(find_duplicates(hash_map, threshold=0)) == 0
 
def test_find_duplicates_empty_input(mock_config):
    assert find_duplicates({}) == {}

