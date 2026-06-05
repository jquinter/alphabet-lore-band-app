import cv2
import json

img = cv2.imread('raw_assets/frame_124.jpg')
with open('raw_assets/contours_coordinates.json') as f:
    coords = json.load(f)

for cid in [66, 67, 68, 69, 70, 71]:
    c = coords[cid - 1]
    crop = img[c['y']:c['y']+c['h'], c['x']:c['x']+c['w']]
    cv2.imwrite(f'raw_assets/crop_{cid}.jpg', crop)
    print(f"Saved crop_{cid}.jpg: shape={crop.shape}, coordinates={c}")
