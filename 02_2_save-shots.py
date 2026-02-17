import sys
import os
import glob
import xml.etree.ElementTree as et

OUTPUT_DIR_NAME = "shot_snapshots"

def main():
    if len(sys.argv) < 2:
        print("Usage: python 02_2_save-shots.py <project_dir>")
        return

    project_dir = sys.argv[1]
    os.chdir(project_dir)

    # glob returns paths.
    search_pattern = os.path.join(OUTPUT_DIR_NAME, "*.png")
    files = glob.glob(search_pattern)

    frames = []
    for file in files:
        basename = os.path.basename(file)
        name_no_ext = os.path.splitext(basename)[0]
        try:
            frames.append(int(name_no_ext))
        except ValueError:
            pass

    frames.sort()

    if not frames:
        print("No snapshots found.")
        return

    if not os.path.exists("project.xml"):
        print("project.xml not found.")
        return

    tree = et.parse("project.xml")
    movie = tree.getroot()
    # frame count
    movie.set("frames", str( frames[-1] - frames[0] ))
    movie.set("start_frame", str( frames[0] ))
    movie.set("end_frame", str( frames[-1] - 1 ))
    tree.write("project.xml")

    with open("shots.txt", "w") as f:
        for i, frame in enumerate(frames):
            if i == len(frames)-1:
                break

            end = frames[i+1]-1
            length = frames[i+1] - frame
            f.write(f"{frame}\t{end}\t{length}\n")

            if i > 0:
                diff = frames[i] - frames[i-1]
                if abs(diff) <= 5:
                    print(f"{frames[i-1]} -> {frames[i]}: {diff}")

    print("don't forget to add FPS information!")
    return

if __name__ == "__main__":
    main()
