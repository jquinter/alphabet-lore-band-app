import json
import numpy as np

with open('raw_assets/motion_data.json') as f:
    data = json.load(f)

sampled_seconds = np.array(data['sampled_seconds'])
motion_matrix = np.array(data['motion_matrix'])
coords = data['coords']

threshold = 1.0

solos = {}
for c in coords:
    solos[c['id']] = []

for sample_idx, sec in enumerate(sampled_seconds):
    active_chars = []
    for c_idx, c in enumerate(coords):
        if motion_matrix[sample_idx, c_idx] > threshold:
            active_chars.append(c['id'])
            
    if len(active_chars) == 1:
        char_id = active_chars[0]
        solos[char_id].append(sec)
    elif len(active_chars) == 2:
        # Sometimes 2 characters might be slightly active due to compression noise,
        # but one is the main one. Let's see if we can still assign it if one dominates heavily.
        motions = [motion_matrix[sample_idx, c_idx] for c_idx in range(len(coords))]
        sorted_indices = np.argsort(motions)[::-1]
        best_idx = sorted_indices[0]
        second_best_idx = sorted_indices[1]
        best_val = motions[best_idx]
        second_best_val = motions[second_best_idx]
        
        # If the best motion is way higher than the second best and above threshold, and second best is very small
        if best_val > 2.0 and second_best_val < 1.2:
            char_id = coords[best_idx]['id']
            solos[char_id].append(sec)

clean_solos = {}
for c in coords:
    secs = solos[c['id']]
    ranges = []
    if secs:
        start = None
        for j in range(len(secs)):
            if start is None:
                start = secs[j]
            if j == len(secs) - 1 or secs[j+1] > secs[j] + 2.0:
                end = secs[j]
                ranges.append((float(start), float(end)))
                start = None
    clean_solos[c['id']] = ranges

# Print all solos
for cid, ranges in clean_solos.items():
    c = coords[cid - 1]
    print(f"Char {cid:2d} (Row {c['row']}, Col {c['col']}): {ranges}")

# Specifically check characters 68 and 69 motion
c68_idx = 68 - 1
c69_idx = 69 - 1
print(f"Char 68 max motion: {np.max(motion_matrix[:, c68_idx])}")
print(f"Char 69 max motion: {np.max(motion_matrix[:, c69_idx])}")

# Let's find times when Char 68 and 69 have their highest motion
top_indices_68 = np.argsort(motion_matrix[:, c68_idx])[::-1][:5]
print("Top times for Char 68:")
for idx in top_indices_68:
    print(f"  Time: {sampled_seconds[idx]:.1f}s, Motion: {motion_matrix[idx, c68_idx]:.2f}, Other active chars: {[coords[j]['id'] for j in range(len(coords)) if motion_matrix[idx, j] > 1.0]}")

top_indices_69 = np.argsort(motion_matrix[:, c69_idx])[::-1][:5]
print("Top times for Char 69:")
for idx in top_indices_69:
    print(f"  Time: {sampled_seconds[idx]:.1f}s, Motion: {motion_matrix[idx, c69_idx]:.2f}, Other active chars: {[coords[j]['id'] for j in range(len(coords)) if motion_matrix[idx, j] > 1.0]}")

with open('raw_assets/solo_ranges.json', 'w') as f:
    json.dump(clean_solos, f, indent=2)
