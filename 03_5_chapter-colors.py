import sys
import os
import os.path
import glob
import cv2
import math
import numpy as np
import scipy.cluster.vq
from lib import hls_sort_key

OUTPUT_DIR_NAME = "chapters"
NUM_CLUSTERS = 10
PIXELS_PER_COLOR = 40

def main():
    if len(sys.argv) < 2:
        print("Usage: python 03_5_chapter-colors.py <project_dir>")
        return

    project_dir = sys.argv[1]
    os.chdir(project_dir)

    if not os.path.exists("shots.txt"):
        print("shots.txt not found")
        return

    if not os.path.exists("chapters.txt"):
        print("chapters.txt not found")
        return

    with open("shots.txt") as f:
        shots = []
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) >= 2:
                shots.append((int(parts[0]), int(parts[1])))

    with open("chapters.txt") as f:
        chapters = [int(line.strip()) for line in f if line.strip()]

    shot_colors_dir = "shot_colors"
    if not os.path.exists(shot_colors_dir):
        print("shot_colors dir not found")
        return

    os.chdir(shot_colors_dir)
    try:
        os.makedirs(OUTPUT_DIR_NAME, exist_ok=True)
    except OSError:
        pass

    filenames = sorted(glob.glob("shot_colors_*.png"))

    # Group shots into chapters
    last_shot_idx = 0
    ch_idx = 1

    # chapters list contains frame numbers: [start, ch1_end, ch2_end, ..., end]
    # ch1 corresponds to interval chapters[0] to chapters[1].

    # The loop in original code:
    # `if end_frame >= chapters[ch]:`
    #   create chapter image from shots `last_shot_nr` to `i`.

    chapter_images = []

    for i, shot in enumerate(shots):
        start_frame, end_frame = shot

        if ch_idx >= len(chapters):
            # Process remaining
            subset = filenames[last_shot_idx:]
            if subset:
                process_chapter(subset, ch_idx, OUTPUT_DIR_NAME)
                chapter_images.append(os.path.join(OUTPUT_DIR_NAME, "chapter_%02d.png" % ch_idx))
            break

        if end_frame >= chapters[ch_idx]:
             # End of chapter
             # shots from last_shot_idx to i (inclusive? Exclusive?)
             # Original: `filenames[last_shot_nr:i]` -> Exclusive of i.
             # So shot i is NOT included in this chapter?
             # If `end_frame` (of shot i) passes the chapter mark, then shot i straddles the mark or is after it.
             # Original code excluded it from current chapter.

             subset = filenames[last_shot_idx:i]
             if subset:
                 process_chapter(subset, ch_idx, OUTPUT_DIR_NAME)
                 chapter_images.append(os.path.join(OUTPUT_DIR_NAME, "chapter_%02d.png" % ch_idx))

             last_shot_idx = i
             ch_idx += 1

    # Cleanup leftover
    if last_shot_idx < len(filenames) and ch_idx < len(chapters):
        subset = filenames[last_shot_idx:]
        if subset:
            process_chapter(subset, ch_idx, OUTPUT_DIR_NAME)
            chapter_images.append(os.path.join(OUTPUT_DIR_NAME, "chapter_%02d.png" % ch_idx))

    # After creating chapter images, iterate them and analyze colors
    # Switch to OUTPUT_DIR_NAME
    os.chdir(OUTPUT_DIR_NAME)

    chapter_files = sorted(glob.glob("chapter_*.png"))

    final_images = []
    data_lines = []

    for file_nr, file_path in enumerate(chapter_files):
        img_orig = cv2.imread(file_path)
        if img_orig is None: continue

        h, w = img_orig.shape[:2]
        img_hls = cv2.cvtColor(img_orig, cv2.COLOR_BGR2HLS)
        a = img_hls.reshape((-1, 3)).astype(float)

        init_cluster = []
        step = w / NUM_CLUSTERS
        # 10 points
        points = []
        for k in range(10):
            # Original code: hardcoded y levels 0.1, 0.1, 0.3, 0.3...
            # k=0,1 -> y=0.1
            # k=2,3 -> y=0.3
            y_fac = 0.1 + 0.2 * (k // 2)
            x = k * step
            y = h * y_fac
            points.append((x, y))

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

        # Build output image
        w_out = PIXELS_PER_COLOR * NUM_CLUSTERS
        output_img = np.zeros((h, w_out, 3), dtype=np.uint8)
        px_count = w * h
        x_pos = 0

        row_colors = [] # Store colors for text file

        for item in centroid_count:
            centroid = item[0]
            count_val = item[1]
            width = int(math.ceil(count_val * w_out / float(px_count)))

            c0 = int(centroid[0]) if not np.isnan(centroid[0]) else 0
            c1 = int(centroid[1]) if not np.isnan(centroid[1]) else 0
            c2 = int(centroid[2]) if not np.isnan(centroid[2]) else 0
            color_int = (c0, c1, c2)

            end_pos = min(x_pos + width, w_out)
            if end_pos > x_pos:
                 output_img[:, x_pos:end_pos] = color_int
                 # BGR color for text file (convert from HLS)
                 # Wait, `color_int` is HLS here.

                 # Convert single pixel HLS to BGR for text report
                 hls_pix = np.array([[[c0, c1, c2]]], dtype=np.uint8)
                 bgr_pix = cv2.cvtColor(hls_pix, cv2.COLOR_HLS2BGR)[0,0]
                 # bgr_pix is [B, G, R]

                 # Append color info: R, G, B, width
                 row_colors.append("%d, %d, %d, %d" % (bgr_pix[2], bgr_pix[1], bgr_pix[0], end_pos - x_pos))

            x_pos += width
            if x_pos >= w_out:
                break

        output_img_bgr = cv2.cvtColor(output_img, cv2.COLOR_HLS2BGR)
        cv2.imwrite(file_path, output_img_bgr) # Overwrite chapter image
        final_images.append(output_img_bgr)

        # Padding missing colors
        missing = NUM_CLUSTERS - len(row_colors)
        for _ in range(missing):
            row_colors.append("0, 0, 0, 0")

        data_lines.append(" _ ".join(row_colors))

    # Save chapter_colors.txt
    with open(os.path.join("..", "..", "chapter_colors.txt"), "w") as f:
        for line in data_lines:
            f.write(line + "\n")

    # Append all chapter images
    # Vertical append
    if final_images:
        # Check widths
        ref_w = final_images[0].shape[1]
        valid_imgs = [img for img in final_images if img.shape[1] == ref_w]
        if valid_imgs:
             res = np.vstack(valid_imgs)
             cv2.imwrite("_CHAPTERS.png", res)

    return

def process_chapter(filenames, ch_idx, output_dir):
    # filenames are relative to current dir (shot_colors)
    images = []
    for f in filenames:
        img = cv2.imread(f)
        if img is not None:
            images.append(img)

    if images:
        # Check widths
        ref_w = images[0].shape[1]
        valid_imgs = [img for img in images if img.shape[1] == ref_w]
        if valid_imgs:
            res = np.vstack(valid_imgs)
            out_path = os.path.join(output_dir, "chapter_%02d.png" % ch_idx)
            cv2.imwrite(out_path, res)

if __name__ == "__main__":
    main()
