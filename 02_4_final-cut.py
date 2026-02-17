import sys
import os
import glob
import cv2

startframe = 0

def mouse_callback(event, x, y, flags, param):
    global startframe
    if event == cv2.EVENT_LBUTTONUP: # left mouse up
        # Create a new cut file
        cut_frame = startframe + x
        filepath = os.path.join("..", "shot_snapshots", "%06d.png" % cut_frame)
        # We don't have the image data here easily, but we can create an empty file or dummy file
        # The original code opened with "w", creating an empty file?
        # "f = open(..., 'w')" creates an empty file.
        # But 02_2_save-shots.py expects .png files. It only checks existence?
        # It does `frames.append`. It doesn't read the image.
        # So creating an empty file named .png is sufficient for 02_2.

        with open(filepath, "w") as f:
            f.write("") # Touch

        print("cut added at %06d" % (cut_frame))

def main():
    global startframe
    if len(sys.argv) < 2:
        print("Usage: python 02_4_final-cut.py <project_dir>")
        return

    project_dir = sys.argv[1]
    os.chdir(project_dir)

    if not os.path.exists("shot_slitscans"):
        print("shot_slitscans not found")
        return

    os.chdir("shot_slitscans")

    bg_img = cv2.imread("non_existent_bg") # Likely fails? Original: cv.CreateImage((576, 576)...)
    # Just use a grey background
    # bg_img = np.zeros((576, 576, 3), dtype=np.uint8) + 180

    files = sorted( glob.glob("*.png") )
    i = 0

    print("Interactive mode. Press ESC to exit, Left/Right to navigate.")

    while i < len(files):
        file = files[i]
        try:
            startframe = int( file.split("_")[3].split(".")[0] )
        except:
             startframe = 0

        print(f"Viewing {file}, Start Frame: {startframe}")

        # cap = cv.CreateFileCapture(file) -> In CV2, just imread for image
        img = cv2.imread(file)
        if img is None:
            print("Failed to read", file)
            i += 1
            continue

        win_name = "slitscan"

        try:
            cv2.namedWindow(win_name, cv2.WINDOW_AUTOSIZE)
            cv2.setMouseCallback(win_name, mouse_callback)
            cv2.imshow(win_name, img)

            key = cv2.waitKey(0)
            if key == 83: # Right arrow (approx, depends on OS) or 'd'
                i += 1
            elif key == 81: # Left arrow or 'a'
                i -= 1
                if i < 0: i = 0
            elif key == 27: # ESC
                break
            elif key == ord('n'): # Next
                i += 1
            elif key == ord('p'): # Prev
                i -= 1
                if i < 0: i = 0
            else:
                 # Default advance
                 i += 1

            cv2.destroyWindow(win_name)

        except cv2.error:
            # Headless environment
            print("No GUI support. Skipping interactive view.")
            break

    os.chdir("../../") # Go back to root

    # Re-run save shots to update project
    # Using sys.executable to run current python
    os.system(f"{sys.executable} 02_2_save-shots.py \"{project_dir}\"")

if __name__ == "__main__":
    main()
