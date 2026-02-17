import cv2
import math
import os
import sys
import xml.etree.ElementTree as et
import time
import numpy as np

DEBUG = False
MAX_FRAMES = 5000
WIDTH = 500
OUTPUT_DIR_NAME = "motion"

def main():
    if len(sys.argv) < 2:
        print("Usage: python 04_1_motion.py <project_dir>")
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

    # Skip frames / Seek
    start_frame = int(movie.attrib.get("start_frame", 0))
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)

    if DEBUG:
        cv2.namedWindow("win", cv2.WINDOW_AUTOSIZE)
        cv2.moveWindow("win", 200, 200)

    pixel_count = None
    prev_img = None

    global_frame_counter = 0
    file_counter = 0

    # Initialize output image
    # (Height, Width, 3)
    output_img = np.zeros((MAX_FRAMES, WIDTH, 3), dtype=np.uint8)

    if not os.path.exists("shots.txt"):
        print("shots.txt not found")
        return

    with open("shots.txt", "r") as f:
        lines = [line.strip() for line in f if line.strip()]

    f_frm = open("motion.txt", "w")
    f_avg = open("motion_shot-avg.txt", "w")

    motion_values_in_shot = []

    t = time.time()

    for nr, line in enumerate(lines):
        print(f"{nr+1} / {len(lines)}")

        parts = line.split("\t")
        if len(parts) < 3: continue
        duration = int(parts[2])

        for frame_counter in range(duration):
            ret, img = cap.read()
            if not ret:
                # print("Error reading frame or EOF")
                break

            if DEBUG:
                cv2.imshow("win", img)

            # Initialization
            if prev_img is None:
                h, w = img.shape[:2]
                pixel_count = float(w * h)
                prev_img = np.zeros_like(img)

            # Diff
            diff = cv2.absdiff(img, prev_img)
            _, diff_thresh = cv2.threshold(diff, 10, 255, cv2.THRESH_BINARY)

            d_color = 0
            chans = cv2.split(diff_thresh)
            for ch in chans:
                d_color += cv2.countNonZero(ch) / pixel_count

            d_color = d_color / 3.0 # 0..1

            motion_values_in_shot.append(d_color)
            prev_img = img.copy()

            f_frm.write("%f\n" % d_color)

            if frame_counter == duration - 1:
                if motion_values_in_shot:
                    avg_motion = sum(motion_values_in_shot) / len(motion_values_in_shot)
                    f_avg.write("%f\t%d\n" % (avg_motion, duration))
                motion_values_in_shot = []

            if frame_counter == 0:
                pass
            else:
                global_frame_counter += 1
                val_byte = int(d_color * 255)
                # Draw row
                row_idx = (global_frame_counter - 1) % MAX_FRAMES
                output_img[row_idx, :] = (val_byte, val_byte, val_byte) # BGR

                if global_frame_counter % MAX_FRAMES == 0:
                    filename = os.path.join(OUTPUT_DIR_NAME, "motion_%03d.png" % file_counter)
                    cv2.imwrite(filename, output_img)
                    file_counter += 1
                    output_img.fill(0)

            if DEBUG:
                 if cv2.waitKey(1) == 27:
                     break

    # Save last partial image
    if global_frame_counter % MAX_FRAMES != 0:
        row_limit = (global_frame_counter) % MAX_FRAMES
        partial_img = output_img[0:row_limit, :]
        filename = os.path.join(OUTPUT_DIR_NAME, "motion_%03d.png" % file_counter)
        cv2.imwrite(filename, partial_img)

    f_frm.close()
    f_avg.close()

    if DEBUG:
        cv2.destroyWindow("win")

    print("%.2f min" % ((time.time()-t) / 60))
    return

if __name__ == "__main__":
    main()
