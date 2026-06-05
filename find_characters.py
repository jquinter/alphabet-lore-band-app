import cv2
import numpy as np

# Load the image
img = cv2.imread('raw_assets/frame_124.jpg')
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# Since background is white, we can invert it
# Background is around 255, let's threshold it
_, thresh = cv2.threshold(gray, 250, 255, cv2.THRESH_BINARY_INV)

# Find rows by taking the horizontal projection
row_proj = np.sum(thresh, axis=1)

# Find indices where row projection is non-zero
row_indices = np.where(row_proj > 500)[0] # Threshold of 500 pixels of non-white

# Group indices into continuous blocks (rows)
rows = []
start = None
for i in range(len(row_indices)):
    if start is None:
        start = row_indices[i]
    if i == len(row_indices) - 1 or row_indices[i+1] > row_indices[i] + 5: # gap of more than 5 pixels
        end = row_indices[i]
        rows.append((start, end))
        start = None

print(f"Found {len(rows)} rows:")
for idx, (r_start, r_end) in enumerate(rows):
    print(f"Row {idx+1}: y={r_start} to {r_end} (height={r_end - r_start})")

# For each row, find columns
all_cells = []
for idx, (r_start, r_end) in enumerate(rows):
    row_img = thresh[r_start:r_end, :]
    col_proj = np.sum(row_img, axis=0)
    col_indices = np.where(col_proj > 50)[0] # Threshold of 50 pixels
    
    cols = []
    c_start = None
    for i in range(len(col_indices)):
        if c_start is None:
            c_start = col_indices[i]
        if i == len(col_indices) - 1 or col_indices[i+1] > col_indices[i] + 5:
            c_end = col_indices[i]
            cols.append((c_start, c_end))
            c_start = None
            
    print(f"Row {idx+1} has {len(cols)} columns")
    for c_idx, (c_start, c_end) in enumerate(cols):
        all_cells.append({
            'row': idx + 1,
            'col': c_idx + 1,
            'y_start': int(r_start),
            'y_end': int(r_end),
            'x_start': int(c_start),
            'x_end': int(c_end)
        })

# Let's save a visual representation to verify
annotated = img.copy()
for cell in all_cells:
    cv2.rectangle(annotated, (cell['x_start'], cell['y_start']), (cell['x_end'], cell['y_end']), (0, 0, 255), 1)
cv2.imwrite('raw_assets/detected_grid.jpg', annotated)

# Save coordinates to json
import json
with open('raw_assets/coordinates.json', 'w') as f:
    json.dump(all_cells, f, indent=2)

print(f"Saved {len(all_cells)} character coordinates to coordinates.json")
