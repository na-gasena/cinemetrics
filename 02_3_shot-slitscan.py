import cv2
import math
import os
import sys
import xml.etree.ElementTree as et
import time
import numpy as np

OUTPUT_DIR_NAME = "shot_slitscans"

def main():
    if len(sys.argv) < 2:
        print("Usage: python 02_3_shot-slitscan.py <project_dir>")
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

    if not os.path.exists("shots.txt"):
        print("shots.txt not found")
        return

    with open("shots.txt", "r") as f:
        lines = [line.strip() for line in f if line.strip()]

    # Seek to absolute start frame
    start_frame_global = int(movie.attrib.get("start_frame", 0))
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame_global)

    t = time.time()

    w_vid = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h_vid = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    for nr, line in enumerate(lines):
        print(f"{nr+1} / {len(lines)}")

        parts = line.split("\t")
        shot_start = int(parts[0])
        shot_end = int(parts[1])
        width = int(parts[2]) # This is number of frames in shot

        output_img = np.zeros((h_vid, width, 3), dtype=np.uint8)

        faktor = float(w_vid) / float(width) if width > 0 else 0

        for frame_counter in range(width):
            ret, img = cap.read()
            if not ret:
                break

            # Recalculate dimensions if needed (sanity check)
            if img.shape[0] != h_vid or img.shape[1] != w_vid:
                 img = cv2.resize(img, (w_vid, h_vid))

            col_nr = faktor * (frame_counter+0.5)
            col_nr = int( math.floor(col_nr) )

            # Clamp col_nr
            col_nr = max(0, min(col_nr, w_vid - 1))

            # Copy column
            # img is (h, w, 3)
            # col is (h, 1, 3) -> we want (h, 3)
            col = img[:, col_nr]
            output_img[:, frame_counter] = col

        cv2.imwrite(os.path.join(OUTPUT_DIR_NAME, f"shot_slitscan_{nr+1:03d}_{shot_start}.png"), output_img)

    print("%.2f min" % ((time.time()-t) / 60))
    return

if __name__ == "__main__":
    main()
