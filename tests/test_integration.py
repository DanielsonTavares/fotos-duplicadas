import pytest
import os
import shutil
import json
from ui import DuplicateFinderGUI
import tkinter as tk

@pytest.fixture
def root():
    root = tk.Tk()
    yield root
    root.destroy()

@pytest.fixture
def app(root):
    return DuplicateFinderGUI(root)

@pytest.fixture
def setup_files(tmp_path):
    # Create a folder with some images
    img_dir = tmp_path / "images"
    img_dir.mkdir()
    
    from PIL import Image
    img1 = Image.new('RGB', (100, 100), color='red')
    img1.save(img_dir / "img1.jpg")
    img1.save(img_dir / "img2.jpg") # Duplicate
    
    img3 = Image.new('RGB', (100, 100), color='blue')
    img3.save(img_dir / "img3.jpg")
    
    return img_dir

def test_index_shifting_regression(app, setup_files):
    # Simulate scan results in result_list
    app.result_list.insert(tk.END, "--- Grupo de Similaridade ---")
    app.result_list.insert(tk.END, f"  - {str(setup_files / 'img1.jpg')}")
    app.result_list.insert(tk.END, f"  - {str(setup_files / 'img2.jpg')}")
    
    # Select both image lines
    app.result_list.selection_set(1)
    app.result_list.selection_set(2)
    
    # Mock the confirmation dialog
    from tkinter import messagebox
    import unittest.mock as mock
    
    with mock.patch('tkinter.messagebox.askyesno', return_value=True), \
         mock.patch('tkinter.messagebox.showinfo'):
        app.delete_selected()
    
    # Both should be deleted from the list
    # Note: the "--- Grupo" line remains
    assert len(app.result_list.get(0, tk.END)) == 1
    assert not os.path.exists(setup_files / 'img1.jpg')
    assert not os.path.exists(setup_files / 'img2.jpg')

def test_backup_folder_creation(app, setup_files):
    app.selected_path.set(str(setup_files))
    app.result_list.insert(tk.END, "  - " + str(setup_files / 'img1.jpg'))
    app.result_list.selection_set(0)
    
    from tkinter import messagebox
    import unittest.mock as mock
    
    with mock.patch('tkinter.messagebox.showinfo'):
        app.move_to_backup()
    
    # Check if backup folder was created and file moved
    backup_dir = setup_files / "duplicates_backup"
    assert backup_dir.exists()
    assert (backup_dir / 'img1.jpg').exists()
    assert not (setup_files / 'img1.jpg').exists()

def test_config_missing_behavior(app, monkeypatch):
    # Remove config.json
    if os.path.exists('config.json'):
        os.rename('config.json', 'config.json.bak')
    
    try:
        app.selected_path.set("/tmp")
        app.result_list.insert(tk.END, "  - /tmp/test.jpg")
        app.result_list.selection_set(0)
        
        from tkinter import messagebox
        import unittest.mock as mock
        with mock.patch('tkinter.messagebox.showerror') as mock_error:
            app.move_to_backup()
            # Should show error because config is missing
            mock_error.assert_called()
    finally:
        if os.path.exists('config.json.bak'):
            os.rename('config.json.bak', 'config.json')
