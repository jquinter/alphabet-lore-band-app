import cv2
import numpy as np
import json

img = cv2.imread('raw_assets/frame_124.jpg')
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# Threshold to find non-white pixels
# Background is 255, so anything less than 240 is character
_, thresh = cv2.threshold(gray, 240, 255, cv2.THRESH_BINARY_INV)

# Find contours
contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

boxes = []
for idx, c in enumerate(contours):
    x, y, w, h = cv2.boundingRect(c)
    area = cv2.contourArea(c)
    # Filter out very small or very large contours
    if w > 10 and h > 10 and area > 100:
        boxes.append({
            'x': x, 'y': y, 'w': w, 'h': h,
            'cx': x + w / 2, 'cy': y + h / 2
        })

print(f"Found {len(boxes)} initial bounding boxes")

# K-means 1D to find the 6 row centers
cy_values = [b['cy'] for b in boxes]
k = 6
centroids = np.linspace(min(cy_values), max(cy_values), k)
for _ in range(100):
    clusters = [[] for _ in range(k)]
    for val in cy_values:
        dist = [abs(val - c) for c in centroids]
        idx = np.argmin(dist)
        clusters[idx].append(val)
    new_centroids = []
    for i in range(k):
        if clusters[i]:
            new_centroids.append(np.mean(clusters[i]))
        else:
            new_centroids.append(centroids[i])
    if np.allclose(centroids, new_centroids):
        break
    centroids = new_centroids

centroids = sorted(centroids)
print(f"Found row centroids: {centroids}")

# Assign each box to a row
rows = [[] for _ in range(k)]
for box in boxes:
    dist = [abs(box['cy'] - c) for c in centroids]
    r_idx = np.argmin(dist)
    rows[r_idx].append(box)

all_sorted_boxes = []
for r_idx, row in enumerate(rows):
    # Sort each row by x-coordinate
    row.sort(key=lambda b: b['x'])
    print(f"Row {r_idx+1} has {len(row)} characters")
    for c_idx, box in enumerate(row):
        all_sorted_boxes.append({
            'id': len(all_sorted_boxes) + 1,
            'row': r_idx + 1,
            'col': c_idx + 1,
            'x': int(box['x']),
            'y': int(box['y']),
            'w': int(box['w']),
            'h': int(box['h']),
            'cx': float(box['cx']),
            'cy': float(box['cy'])
        })

# Let's draw them
annotated = img.copy()
for box in all_sorted_boxes:
    cv2.rectangle(annotated, (box['x'], box['y']), (box['x'] + box['w'], box['y'] + box['h']), (0, 255, 0), 2)
    # Add text label
    cv2.putText(annotated, f"{box['row']}-{box['col']}", (box['x'], box['y'] - 5),
                cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)

cv2.imwrite('raw_assets/contours_grid.jpg', annotated)

with open('raw_assets/contours_coordinates.json', 'w') as f:
    json.dump(all_sorted_boxes, f, indent=2)

print("Saved coordinates to contours_coordinates.json")
