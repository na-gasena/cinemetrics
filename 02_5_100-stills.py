import cv2
import math
import os
import sys
import xml.etree.ElementTree as et

OUTPUT_DIR = "100_stills"
WIDTH = 240

def main():
    if len(sys.argv) < 2:
        print("Usage: python 02_5_100-stills.py <project_dir>")
        return

    project_dir = sys.argv[1]
    os.chdir(project_dir)

    try:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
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

    start_frame = int( movie.attrib.get("start_frame", 0) )
    end_frame = int( movie.attrib.get("end_frame", int(cap.get(cv2.CAP_PROP_FRAME_COUNT))) )

    # Seek to start
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)

    total_frames = end_frame - start_frame
    if total_frames <= 0:
        total_frames = 1

    every_nth_frame = int( total_frames / 100 )
    if every_nth_frame < 1:
        every_nth_frame = 1

    print(f"every {every_nth_frame} frames")

    frame_idx = start_frame
    counter = 1

    while True:
        # print(counter)
        if frame_idx > end_frame:
            break

        ret, img = cap.read()
        if not ret:
            break

        h, w = img.shape[:2]
        new_h = int( h * float(WIDTH)/w )
        img_small = cv2.resize(img, (WIDTH, new_h), interpolation=cv2.INTER_CUBIC)

        cv2.imwrite(os.path.join(OUTPUT_DIR, "still_%07d.jpg" % (frame_idx)), img_small)

        frames_to_skip = every_nth_frame - 1

        for _ in range(frames_to_skip):
            if not cap.grab():
                break

        frame_idx += every_nth_frame
        counter += 1

    return

if __name__ == "__main__":
    main()
