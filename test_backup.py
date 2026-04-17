import os
import shutil
import json
import unittest

def simulate_move_to_backup(selected_paths, source_dir, config_path='config.json'):
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    backup_dir = os.path.join(source_dir, config['default_move_folder'])
    if not os.path.exists(backup_dir):
        os.makedirs(backup_dir)

    moved_files = []
    for path in selected_paths:
        try:
            dest = os.path.join(backup_dir, os.path.basename(path))
            shutil.move(path, dest)
            moved_files.append(path)
        except Exception as e:
            print(f"Error moving {path}: {e}")
    return moved_files

class TestBackupFeature(unittest.TestCase):
    def setUp(self):
        self.test_dir = "test_backup_dir"
        os.makedirs(self.test_dir, exist_ok=True)
        self.config_path = "test_config.json"
        # Ensure config exists
        with open(self.config_path, 'w') as f:
            json.dump({"default_move_folder": "duplicates_backup"}, f)
        
        # Create dummy files
        self.file1 = os.path.join(self.test_dir, "img1.jpg")
        self.file2 = os.path.join(self.test_dir, "img2.jpg")
        with open(self.file1, "w") as f: f.write("data1")
        with open(self.file2, "w") as f: f.write("data2")

    def tearDown(self):
        import shutil
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
        if os.path.exists(self.config_path):
            os.remove(self.config_path)

    def test_move_files_to_backup(self):
        paths_to_move = [self.file1, self.file2]
        moved = simulate_move_to_backup(paths_to_move, self.test_dir, self.config_path)
        
        self.assertEqual(len(moved), 2)
        
        backup_dir = os.path.join(self.test_dir, "duplicates_backup")
        self.assertTrue(os.path.exists(os.path.join(backup_dir, "img1.jpg")))
        self.assertTrue(os.path.exists(os.path.join(backup_dir, "img2.jpg")))
        self.assertFalse(os.path.exists(self.file1))
        self.assertFalse(os.path.exists(self.file2))

if __name__ == "__main__":
    unittest.main()
