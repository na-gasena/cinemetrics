import cv2
import os
import sys
import glob
import numpy as np

OUTPUT_DIR_NAME = "downsampled"
INPUT_DIR_NAME = "motion"

def main():
    if len(sys.argv) < 2:
        print("Usage: python 04_2_sort_motion_spectrum.py <project_dir>")
        return

    project_dir = sys.argv[1]
    motion_dir = os.path.join(project_dir, INPUT_DIR_NAME)

    if not os.path.exists(motion_dir):
        print(f"{motion_dir} not found")
        return

    os.chdir(motion_dir)

    try:
        os.makedirs(OUTPUT_DIR_NAME, exist_ok=True)
    except OSError:
        pass

    files = sorted(glob.glob("motion_*.png"))
    resized_images = []

    print("Resizing images...")
    for i, file in enumerate(files):
        img = cv2.imread(file)
        if img is None: continue

        resized = cv2.resize(img, (500, 500), interpolation=cv2.INTER_AREA)

        out_path = os.path.join(OUTPUT_DIR_NAME, "motion_%02d.png" % i)
        cv2.imwrite(out_path, resized)
        resized_images.append(resized)

    if not resized_images:
        print("No images found")
        return

    print("Appending result.png...")
    result = np.vstack(resized_images)

    result_path = os.path.join(OUTPUT_DIR_NAME, "result.png")
    cv2.imwrite(result_path, result)

    print("Sorting rows...")
    rows = []
    for y in range(result.shape[0]):
        row = result[y, :, :]
        val = row[0, 0]
        rows.append((val, row))

    rows.sort(key=lambda x: x[0], reverse=True)

    sorted_rows = [r[1] for r in rows]
    result_sorted = np.array(sorted_rows)

    cv2.imwrite(os.path.join(OUTPUT_DIR_NAME, "result_sorted.png"), result_sorted)

    return

if __name__ == "__main__":
    main()
