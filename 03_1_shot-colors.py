import cv2
import numpy as np
import scipy.cluster.vq
import os
import sys
import xml.etree.ElementTree as et
import time
import math
from lib import hls_sort_key

DEBUG = False
NUM_CLUSTERS = 5
PIXELS_PER_COLOR = 20
EVERY_NTH_FRAME = 5
OUTPUT_DIR_NAME = "shot_colors"

def main():
    if len(sys.argv) < 2:
        print("Usage: python 03_1_shot-colors.py <project_dir>")
        return

    project_dir = sys.argv[1]
    os.chdir(project_dir)

    try:
        os.makedirs(OUTPUT_DIR_NAME, exist_ok=True)
    except OSError:
        pass

    if not os.path.exists("project.xml"):
        print("project.xml not found")
        return

    tree = et.parse("project.xml")
    movie = tree.getroot()
    file_path = movie.attrib["path"]

    cap = cv2.VideoCapture(file_path)
    if not cap.isOpened():
        print(f"Error opening video: {file_path}")
        return

    start_frame = int(movie.attrib.get("start_frame", 0))
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)

    if DEBUG:
        cv2.namedWindow("win", cv2.WINDOW_AUTOSIZE)
        cv2.moveWindow("win", 200, 200)

    t = time.time()

    if not os.path.exists("shots.txt"):
        print("shots.txt not found")
        return

    with open("shots.txt", "r") as f:
        # Each line: start, end, duration
        lines = [line.strip() for line in f if line.strip()]

    scene_durations = []
    for line in lines:
        parts = line.split("\t")
        if len(parts) >= 3:
             scene_durations.append(int(parts[2]))

    for scene_nr, duration in enumerate(scene_durations):
        print(f"shot #{scene_nr} / {len(scene_durations)-1}")

        # Calculate height of output image
        h = int(math.ceil(float(duration) / EVERY_NTH_FRAME))
        if h == 0: h = 1 # minimal height

        w_out = PIXELS_PER_COLOR * NUM_CLUSTERS
        output_img = np.zeros((h, w_out, 3), dtype=np.uint8)

        frame_counter = 0

        for i in range(duration):
            ret, img_orig = cap.read()
            if not ret:
                break

            if i % EVERY_NTH_FRAME != 0:
                continue

            if frame_counter >= h:
                continue

            # Resize to 1/4
            orig_h, orig_w = img_orig.shape[:2]
            new_w = int(orig_w/4.0)
            new_h = int(orig_h/4.0)

            if new_w == 0 or new_h == 0:
                 img_small = img_orig
                 new_w, new_h = orig_w, orig_h
            else:
                 img_small = cv2.resize(img_orig, (new_w, new_h), interpolation=cv2.INTER_AREA)

            if DEBUG:
                cv2.imshow("win", img_small)

            # Convert to HLS
            img_hls = cv2.cvtColor(img_small, cv2.COLOR_BGR2HLS)

            # Flatten to (N, 3) float array for k-means
            a = img_hls.reshape((-1, 3)).astype(float)

            # Initial centroids
            init_cluster = []
            ys = [int(new_h * 0.25), int(new_h * 0.75)]
            xs = [int(new_w * 0.25), int(new_w * 0.75)]

            for y in ys:
                for x in xs:
                    idx = y * new_w + x
                    if idx < len(a):
                        init_cluster.append(a[idx])
                    else:
                        init_cluster.append(a[0])

            mid_idx = int(new_h/2.0) * new_w + int(new_w/2.0)
            if mid_idx < len(a):
                init_cluster.insert(2, a[mid_idx])
            else:
                 init_cluster.insert(2, a[0])

            init_cluster = np.array(init_cluster)

            try:
                # Need at least k unique points?
                centroids, labels = scipy.cluster.vq.kmeans2(a, init_cluster, minit='matrix')
            except Exception as e:
                # print(f"KMeans failed for frame {i}: {e}")
                try:
                    centroids, labels = scipy.cluster.vq.kmeans2(a, NUM_CLUSTERS, minit='points')
                except:
                     # If image is uniform color
                     centroids = np.array([a[0]] * NUM_CLUSTERS)
                     labels = np.zeros(len(a), dtype=int)

            counts, bins = np.histogram(labels, bins=len(centroids), range=(0, len(centroids)))

            centroid_count = []
            for k in range(len(centroids)):
                if counts[k] > 0:
                    centroid_count.append((centroids[k], counts[k]))

            centroid_count.sort(key=hls_sort_key)

            px_count = new_w * new_h
            x_pos = 0

            for item in centroid_count:
                centroid = item[0] # [H, L, S] float
                count_val = item[1]

                width = count_val * w_out
                width = int(math.ceil(width / float(px_count)))

                # Check for NaNs
                c0 = int(centroid[0]) if not np.isnan(centroid[0]) else 0
                c1 = int(centroid[1]) if not np.isnan(centroid[1]) else 0
                c2 = int(centroid[2]) if not np.isnan(centroid[2]) else 0

                color_int = (c0, c1, c2)

                end_pos = min(x_pos + width, w_out)
                if end_pos > x_pos:
                     output_img[frame_counter, x_pos:end_pos] = color_int

                x_pos += width
                if x_pos >= w_out:
                    break

            if DEBUG:
                 if cv2.waitKey(1) == 27:
                     return

            frame_counter += 1

        output_img_bgr = cv2.cvtColor(output_img, cv2.COLOR_HLS2BGR)
        filename = os.path.join(OUTPUT_DIR_NAME, "shot_colors_%04d.png" % (scene_nr))
        cv2.imwrite(filename, output_img_bgr)

    if DEBUG:
        cv2.destroyWindow("win")

    print("%.2f min" % ((time.time()-t) / 60))
    return

if __name__ == "__main__":
    main()
