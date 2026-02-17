import sys
import cv2
import time
import os
import os.path
import xml.etree.ElementTree as et
import numpy as np

# DEBUG = True
DEBUG = False

OUTPUT_DIR_NAME = "shot_snapshots"

def main():
    BLACK_AND_WHITE = False
    THRESHOLD = 0.48
    BW_THRESHOLD = 0.4

    if len(sys.argv) < 2:
        print("Usage: python 02_1_shot-detection.py <project_dir>")
        return

    project_dir = sys.argv[1]
    os.chdir(project_dir)

    try:
        os.makedirs(OUTPUT_DIR_NAME, exist_ok=True)
    except OSError:
        pass

    if len(sys.argv) > 2:
        if sys.argv[2] == "bw":
            BLACK_AND_WHITE = True
            THRESHOLD = BW_THRESHOLD
            print("##########")
            print(" B/W MODE")
            print("##########")

    if not os.path.exists("project.xml"):
        print(f"Error: project.xml not found in {project_dir}")
        return

    tree = et.parse("project.xml")
    movie = tree.getroot()
    file_path = movie.attrib["path"]

    cap = cv2.VideoCapture(file_path)
    if not cap.isOpened():
        print(f"Error opening video file: {file_path}")
        return

    if DEBUG:
        cv2.namedWindow("win", cv2.WINDOW_AUTOSIZE)
        cv2.moveWindow("win", 200, 200)

    hist = None
    prev_hist = None
    prev_img = None

    pixel_count = None
    frame_counter = 0

    last_frame_black = False
    black_frame_start = -1

    t = time.time()

    while True:
        ret, img_orig = cap.read()

        if not ret: # eof
            if prev_img is not None:
                cv2.imwrite(os.path.join(OUTPUT_DIR_NAME, "%06d.png" % (frame_counter-1)), prev_img)
            # movie.set("frames", str(frame_counter))
            # tree.write("project.xml")
            break

        # Resize to 1/4
        h, w = img_orig.shape[:2]
        new_h, new_w = int(h/4), int(w/4)
        if new_h == 0 or new_w == 0:
             # Handle extremely small images gracefully
             img = img_orig.copy()
        else:
             img = cv2.resize(img_orig, (new_w, new_h), interpolation=cv2.INTER_AREA)

        if frame_counter == 0: # first frame
            cv2.imwrite(os.path.join(OUTPUT_DIR_NAME, "%06d.png" % (0)), img)
            pixel_count = img.shape[0] * img.shape[1]
            prev_img = np.zeros_like(img) # Placeholder, will be overwritten

        if DEBUG and frame_counter % 2 == 1:
            cv2.imshow("win", img)

        img_hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

        if prev_img is None:
             prev_img = np.zeros_like(img_hsv)

        # #####################
        # METHOD #1: find the number of pixels that have (significantly) changed
        # Compare HSV images
        # Note: prev_img here stores the HSV version of the previous frame (see end of loop)
        diff = cv2.absdiff(img_hsv, prev_img)
        _, diff_thresh = cv2.threshold(diff, 10, 255, cv2.THRESH_BINARY)

        d_color = 0
        diff_channels = cv2.split(diff_thresh)
        for ch in diff_channels:
             d_color += float(cv2.countNonZero(ch)) / float(pixel_count)

        if not BLACK_AND_WHITE:
            d_color = float(d_color/3.0) # 0..1

        # #####################
        # METHOD #2: Histograms
        # 3D histogram on HSV
        # Ranges: H: 0-180 (OpenCV), S: 0-256, V: 0-256
        hist_size = [50, 50, 50]
        hist_ranges = [0, 180, 0, 256, 0, 256]

        hist = cv2.calcHist([img_hsv], [0, 1, 2], None, hist_size, hist_ranges)
        cv2.normalize(hist, hist, alpha=1, norm_type=cv2.NORM_L1)

        if prev_hist is None:
            prev_hist = hist.copy()
            prev_img = img_hsv.copy()
            frame_counter += 1
            continue

        d_hist = cv2.compareHist(prev_hist, hist, cv2.HISTCMP_INTERSECT)

        # combine both methods to make a decision
        score = (0.4 * d_color + 0.6 * (1 - d_hist))

        if score >= THRESHOLD:
            if DEBUG:
                # winsound...
                pass
            print("%.3f %.3f %.3f %d" % (score, d_color, 1-d_hist, frame_counter))
            # Save the original RGB (BGR) image, not the HSV one
            cv2.imwrite(os.path.join(OUTPUT_DIR_NAME, "%06d.png" % (frame_counter)), img)

        prev_hist = hist.copy()

        # #####################
        # METHOD #3: detect series of (almost) black frames
        h_plane, s_plane, v_plane = cv2.split(img_hsv)
        average = cv2.mean(v_plane)[0]

        if average <= 0.6:
            if not last_frame_black: # possible the start
                print("start", frame_counter)
                black_frame_start = frame_counter
            last_frame_black = True
        else:
            if last_frame_black: # end of a series of black frames
                cut_at = black_frame_start + int( (frame_counter - black_frame_start) / 2 )
                print("end", frame_counter, "cut at", cut_at)
                img_black = np.zeros_like(img)
                img_black[:] = (0, 255, 0) # Green
                cv2.imwrite(os.path.join(OUTPUT_DIR_NAME, "%06d.png" % (cut_at)), img_black)
            last_frame_black = False

        prev_img = img_hsv.copy()
        frame_counter += 1

        if DEBUG:
             if cv2.waitKey(1) == 27:
                 break

    if DEBUG:
        cv2.destroyWindow("win")

    print("%.2f min" % ((time.time()-t) / 60))
    return

if __name__ == "__main__":
    main()
