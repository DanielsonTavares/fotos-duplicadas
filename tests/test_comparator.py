import pytest
import json
from comparator import find_duplicates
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

def test_find_duplicates_empty_input(mock_config):
    assert find_duplicates({}) == {}

def test_find_duplicates_empty_input(mock_config):
    assert find_duplicates({}) == {}

def test_find_duplicates_empty_input(mock_config):
    assert find_duplicates({}) == {}
