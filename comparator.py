import json
 
def load_config():
    with open('config.json', 'r') as f:
        return json.load(f)

def percent_to_threshold(percent):
    """Converts similarity percentage (0-100) to Hamming distance threshold (0-64)."""
    return int(64 * (1 - percent / 100))
 
def find_duplicates(hash_map, threshold=None):

    if threshold is None:
        config = load_config()
        threshold = config['similarity_threshold']
    
    # hash_map: {path: hash}
    paths = list(hash_map.keys())
    hashes = list(hash_map.values())
    
    duplicates = {}
    visited = set()

    for i in range(len(paths)):
        if paths[i] in visited:
            continue
            
        group = [paths[i]]
        for j in range(i + 1, len(paths)):
            if paths[j] in visited:
                continue
                
            # distance is the number of bits that differ
            distance = hashes[i] - hashes[j]
            if distance <= threshold:
                group.append(paths[j])
                visited.add(paths[j])
        
        if len(group) > 1:
            duplicates[paths[i]] = group
            visited.add(paths[i])
            
    return duplicates
