import os
import json

def load_config():
    with open('config.json', 'r') as f:
        return json.load(f)

def scan_images(directory):
    config = load_config()
    extensions = set(config['supported_extensions'])
    image_files = []
    
    for root, _, files in os.walk(directory):
        for file in files:
            if os.path.splitext(file)[1].lower() in extensions:
                image_files.append(os.path.join(root, file))
                
    return image_files
