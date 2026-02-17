import cv2
import numpy as np
import scipy.cluster.vq
import os
import sys
import math
import glob
from lib import hls_sort_key

DEBUG = False
NUM_CLUSTERS = 5
PIXELS_PER_COLOR = 40
OUTPUT_DIR_NAME = "shot_colors"

def main():
    if len(sys.argv) < 2:
        print("Usage: python 03_2_shot-colors_avg.py <project_dir>")
        return

    project_dir = sys.argv[1]
    os.chdir(project_dir)

    # Check if output dir exists
    if not os.path.exists(OUTPUT_DIR_NAME):
        print(f"{OUTPUT_DIR_NAME} not found")
        return

    # Process all shot_colors_*.png
    # But wait, original code:
    # os.chdir(OUTPUT_DIR_NAME)
    # for file in os.listdir(...)
    # It overwrites the files with a quantized version?
    # Original:
    # cv.SaveImage(os.path.join(OUTPUT_DIR_NAME, file), output_img_rgb)
    # Yes, it overwrites the files inside `shot_colors` directory (which were created by 03_1).
    # It re-analyzes them (kmeans) to simplify them?
    # 03_1: one row per frame (Nth).
    # 03_2: one row per shot?
    # Original:
    # `output_img = cv.CreateImage((PIXELS_PER_COLOR*NUM_CLUSTERS, h), cv.IPL_DEPTH_8U, 3)`
    # `h` is rows of input image (which is num samples in shot).
    # So it preserves height. It just re-clusters colors in each shot visualization?
    # Yes.

    files = sorted(glob.glob(os.path.join(OUTPUT_DIR_NAME, "shot_colors_*.png")))

    for file_path in files:
        print(f"Processing {file_path}")
        img_orig = cv2.imread(file_path)
        if img_orig is None:
            continue

        h, w = img_orig.shape[:2]

        img_hls = cv2.cvtColor(img_orig, cv2.COLOR_BGR2HLS)

        # Flatten
        a = img_hls.reshape((-1, 3)).astype(float)

        # Init centroids
        init_cluster = []
        step = w / NUM_CLUSTERS
        # Fixed points sampling
        points = [(0*step, h*0.1), (1*step, h*0.3), (2*step, h*0.5), (3*step, h*0.7), (4*step, h*0.9)]
        for x, y in points:
            x, y = int(x), int(y)
            if y < h and x < w:
                init_cluster.append(a[y*w + x])
            else:
                init_cluster.append(a[0])

        init_cluster = np.array(init_cluster)

        try:
            centroids, labels = scipy.cluster.vq.kmeans2(a, init_cluster, minit='matrix')
        except:
             try:
                 centroids, labels = scipy.cluster.vq.kmeans2(a, NUM_CLUSTERS, minit='points')
             except:
                 centroids = np.array([a[0]] * NUM_CLUSTERS)
                 labels = np.zeros(len(a), dtype=int)

        counts, bins = np.histogram(labels, bins=len(centroids), range=(0, len(centroids)))

        centroid_count = []
        for k in range(len(centroids)):
            if counts[k] > 0:
                centroid_count.append((centroids[k], counts[k]))

        centroid_count.sort(key=hls_sort_key)

        # Output image
        w_out = PIXELS_PER_COLOR * NUM_CLUSTERS
        output_img = np.zeros((h, w_out, 3), dtype=np.uint8)

        px_count = w * h
        x_pos = 0

        for item in centroid_count:
            centroid = item[0]
            count_val = item[1]

            width = count_val * w_out
            width = int(math.ceil(width / float(px_count)))

            c0 = int(centroid[0]) if not np.isnan(centroid[0]) else 0
            c1 = int(centroid[1]) if not np.isnan(centroid[1]) else 0
            c2 = int(centroid[2]) if not np.isnan(centroid[2]) else 0
            color_int = (c0, c1, c2)

            end_pos = min(x_pos + width, w_out)
            if end_pos > x_pos:
                 output_img[:, x_pos:end_pos] = color_int

            x_pos += width
            if x_pos >= w_out:
                break

        output_img_bgr = cv2.cvtColor(output_img, cv2.COLOR_HLS2BGR)
        cv2.imwrite(file_path, output_img_bgr) # Overwrite

    print("Appending result.png...")
    # Concatenate all processed images vertically
    # But sizes might differ (height varies with shot duration). Width should be consistent (PIXELS_PER_COLOR*NUM_CLUSTERS).

    images = []
    for file_path in files:
        img = cv2.imread(file_path)
        if img is not None:
             images.append(img)

    if images:
        # Check widths
        ref_w = images[0].shape[1]
        # Resize if width matches? Width should be 200 (40*5).
        # np.vstack requires same width.

        valid_images = [img for img in images if img.shape[1] == ref_w]
        if len(valid_images) < len(images):
            print("Warning: some images had different widths.")

        if valid_images:
            result = np.vstack(valid_images)
            cv2.imwrite(os.path.join(OUTPUT_DIR_NAME, "result.png"), result)
            print("Saved result.png")

    return

if __name__ == "__main__":
    main()
