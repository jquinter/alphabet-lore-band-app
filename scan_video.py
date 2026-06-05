import cv2
import numpy as np

# Load video
cap = cv2.VideoCapture('raw_assets/video.mp4')
fps = cap.get(cv2.CAP_PROP_FPS)
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
duration = total_frames / fps

print(f"FPS: {fps}, Total Frames: {total_frames}, Duration: {duration:.2f}s")

# Sample a frame every 5 seconds and check its average pixel color
# and template match with the first frame to see if it changes.
ref_frame = cv2.imread('raw_assets/frame_124.jpg')
ref_gray = cv2.cvtColor(ref_frame, cv2.COLOR_BGR2GRAY)

changes = []
for sec in range(0, int(duration), 5):
    cap.set(cv2.CAP_PROP_POS_MSEC, sec * 1000)
    ret, frame = cap.read()
    if not ret:
        break
    
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Calculate similarity with the reference frame
    diff = cv2.absdiff(ref_gray, gray)
    mean_diff = np.mean(diff)
    
    # Also count percentage of white pixels (background is 255)
    white_ratio = np.mean(gray > 240)
    
    changes.append((sec, mean_diff, white_ratio))

# Print changes where similarity is very low (large mean diff) or white ratio is different
print("Checking for scene changes...")
current_scene = "grid"
for sec, diff_val, white in changes:
    # If mean difference with the grid template is very large, it's a different scene
    if diff_val > 50:
        scene = "non-grid"
    else:
        scene = "grid"
    
    print(f"Time: {sec:4d}s | Mean Diff: {diff_val:6.2f} | White Ratio: {white:5.2%} | Scene: {scene}")

cap.release()
