import numpy as np
import cv2
import json

# Let's load the audio of the video using OpenCV or scipy
# We can extract a wav file from the video first to analyze it.
import subprocess

print("Extracting audio as WAV for analysis...")
subprocess.run([
    'ffmpeg', '-y', '-i', 'raw_assets/video.mp4',
    '-vn', '-acodec', 'pcm_s16le', '-ar', '44100', '-ac', '1',
    'raw_assets/audio_mono.wav'
], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

import scipy.io.wavfile as wavfile

sample_rate, data = wavfile.read('raw_assets/audio_mono.wav')
print(f"Loaded audio: {data.shape[0]} samples at {sample_rate}Hz (duration: {data.shape[0]/sample_rate:.2f}s)")

# Let's take a section of the audio where many characters are playing (e.g. t=600s to 630s)
start_sample = int(600 * sample_rate)
end_sample = int(630 * sample_rate)
sig = data[start_sample:end_sample].astype(float)

# Autocorrelation to find period
# We expect the loop length to be around 4 to 8 seconds.
# 4 seconds = 176400 samples
# 8 seconds = 352800 samples
min_lag = int(3.0 * sample_rate)
max_lag = int(10.0 * sample_rate)

print("Calculating autocorrelation...")
# Subsample signal to speed up calculation
subsample = 4
sig_sub = sig[::subsample]
sr_sub = sample_rate // subsample

lag_start = min_lag // subsample
lag_end = max_lag // subsample

# Compute autocorrelation for lags in range
r = np.zeros(lag_end - lag_start)
for idx, lag in enumerate(range(lag_start, lag_end)):
    # Calculate correlation
    # We can use dot product of overlapping parts
    n = len(sig_sub) - lag
    corr = np.dot(sig_sub[:n], sig_sub[lag:]) / n
    r[idx] = corr

# Find peak in the autocorrelation
peak_idx = np.argmax(r)
best_lag = lag_start + peak_idx
loop_duration = (best_lag * subsample) / sample_rate

print(f"Best lag: {best_lag * subsample} samples")
print(f"Detected loop duration: {loop_duration:.6f} seconds")

# Let's check BPM assuming 8 beats, 12 beats, 16 beats, or 32 beats
for beats in [8, 12, 16, 24, 32]:
    bpm = (beats / loop_duration) * 60
    print(f"  If loop is {beats} beats: BPM = {bpm:.2f}")

# Let's clean up
import os
if os.path.exists('raw_assets/audio_mono.wav'):
    os.remove('raw_assets/audio_mono.wav')
