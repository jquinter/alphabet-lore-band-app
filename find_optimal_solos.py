import json
import numpy as np

# Load motion data
with open('raw_assets/motion_data.json') as f:
    data = json.load(f)

sampled_seconds = np.array(data['sampled_seconds'])
motion_matrix = np.array(data['motion_matrix'])
coords = data['coords']

# Merge 68 and 69
# 68 is index 67, 69 is index 68.
# Let's create a new list of coords and a new motion matrix.
new_coords = []
merged_motion_matrix = []

c68 = coords[67]
c69 = coords[68]

# Merged coordinates
merged_coord = {
    'id': 68, # We will use ID 68 for the merged character
    'row': 5,
    'col': 13,
    'x': min(c68['x'], c69['x']),
    'y': min(c68['y'], c69['y']),
    'w': max(c68['x'] + c68['w'], c69['x'] + c69['w']) - min(c68['x'], c69['x']),
    'h': max(c68['y'] + c68['h'], c69['y'] + c69['h']) - min(c68['y'], c69['y']),
    'name': 'red_bar_legs'
}

# Rebuild coords and matrix
coords_map = {}
new_idx = 0
for idx, c in enumerate(coords):
    if c['id'] == 68:
        # Save merged
        coords_map[new_idx] = merged_coord
        new_coords.append(merged_coord)
        new_idx += 1
    elif c['id'] == 69:
        # Skip, already merged
        continue
    else:
        # Keep original but update ID if needed (we'll keep IDs but adjust after 68)
        updated_c = c.copy()
        if c['id'] > 69:
            updated_c['id'] = c['id'] - 1 # shift down
        coords_map[new_idx] = updated_c
        new_coords.append(updated_c)
        new_idx += 1

# Rebuild motion matrix
for sample_idx in range(len(motion_matrix)):
    row_motions = []
    for idx, c in enumerate(coords):
        if c['id'] == 68:
            # Merged motion is max of both parts
            m = max(motion_matrix[sample_idx, 67], motion_matrix[sample_idx, 68])
            row_motions.append(m)
        elif c['id'] == 69:
            continue
        else:
            row_motions.append(motion_matrix[sample_idx, idx])
    merged_motion_matrix.append(row_motions)

merged_motion_matrix = np.array(merged_motion_matrix) # Shape: (NumSamples, 81)

print(f"Merged coords: {len(new_coords)} characters. Motion matrix shape: {merged_motion_matrix.shape}")

# Now for each of the 81 characters, find a 4-second solo window.
# 4 seconds at 2 fps is 8 samples.
window_size = 8
optimal_solos = []

for c_idx, c in enumerate(new_coords):
    best_score = -99999
    best_start_sec = 0.0
    best_end_sec = 0.0
    
    # Slide a window across the entire video
    for i in range(len(sampled_seconds) - window_size):
        window_motion = merged_motion_matrix[i:i+window_size, :]
        
        # Calculate target character motion in the window
        target_motion = np.mean(window_motion[:, c_idx])
        
        # Calculate other characters' motion in the window
        other_indices = [j for j in range(len(new_coords)) if j != c_idx]
        other_motion = np.mean(window_motion[:, other_indices])
        
        # Score: target motion should be high, others should be low
        score = target_motion - 2.0 * other_motion
        
        if score > best_score:
            best_score = score
            best_start_sec = sampled_seconds[i]
            best_end_sec = sampled_seconds[i + window_size - 1]
            
    optimal_solos.append({
        'id': c['id'],
        'row': c['row'],
        'col': c['col'],
        'x': c['x'],
        'y': c['y'],
        'w': c['w'],
        'h': c['h'],
        'start': float(best_start_sec),
        'end': float(best_end_sec),
        'score': float(best_score)
    })

# Print optimal solos
for os in optimal_solos[:15]:
    print(f"Char {os['id']:2d} (Row {os['row']}, Col {os['col']}): solo at {os['start']:.1f}s to {os['end']:.1f}s, score={os['score']:.2f}")

print("...")
for os in optimal_solos[-15:]:
    print(f"Char {os['id']:2d} (Row {os['row']}, Col {os['col']}): solo at {os['start']:.1f}s to {os['end']:.1f}s, score={os['score']:.2f}")

# Save results
with open('raw_assets/optimal_solos.json', 'w') as f:
    json.dump(optimal_solos, f, indent=2)

print("Saved optimal solos to optimal_solos.json")
