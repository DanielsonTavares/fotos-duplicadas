import os
import pytest
import json
from scanner import scan_images

@pytest.fixture
def temp_dir(tmp_path):
    return tmp_path

@pytest.fixture
def mock_config(tmp_path):
    config = {
        "supported_extensions": [".jpg", ".jpeg", ".png", ".webp"],
        "similarity_threshold": 5,
        "default_move_folder": "backup"
    }
    config_file = tmp_path / "config.json"
    config_file.write_text(json.dumps(config))
    return config_file

def test_scan_images_empty_dir(temp_dir, mock_config, monkeypatch):
    # Mock load_config to use our temporary config
    import scanner
    monkeypatch.setattr(scanner, "load_config", lambda: json.load(open(mock_config)))
    
    assert scan_images(str(temp_dir)) == []

def test_scan_images_no_supported_files(temp_dir, mock_config, monkeypatch):
    import scanner
    monkeypatch.setattr(scanner, "load_config", lambda: json.load(open(mock_config)))
    
    (temp_dir / "test.txt").write_text("hello")
    (temp_dir / "test.pdf").write_text("hello")
    
    assert scan_images(str(temp_dir)) == []

def test_scan_images_supported_files(temp_dir, mock_config, monkeypatch):
    import scanner
    monkeypatch.setattr(scanner, "load_config", lambda: json.load(open(mock_config)))
    
    (temp_dir / "img1.jpg").write_text("fake data")
    (temp_dir / "img2.png").write_text("fake data")
    (temp_dir / "doc.txt").write_text("fake data")
    
    files = scan_images(str(temp_dir))
    assert len(files) == 2
    assert any("img1.jpg" in f for f in files)
    assert any("img2.png" in f for f in files)

def test_scan_images_recursive(temp_dir, mock_config, monkeypatch):
    import scanner
    monkeypatch.setattr(scanner, "load_config", lambda: json.load(open(mock_config)))
    
    sub = temp_dir / "sub"
    sub.mkdir()
    (temp_dir / "root.jpg").write_text("data")
    (sub / "inner.jpg").write_text("data")
    
    files = scan_images(str(temp_dir))
    assert len(files) == 2
