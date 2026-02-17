import os
import sys
import xml.etree.ElementTree as et

def main():
    if len(sys.argv) < 2:
        print("Usage: python 03_4_adjust-chapters.py <project_dir>")
        return

    project_dir = sys.argv[1]
    os.chdir(project_dir)

    if not os.path.exists("project.xml"):
        print("project.xml not found")
        return

    tree = et.parse("project.xml")

    movie = tree.getroot()
    # duration = int( movie.attrib["frames"] )
    start_frame = int( movie.attrib.get("start_frame", 0) )
    end_frame = int( movie.attrib.get("end_frame", 0) )

    if not os.path.exists("chapters.txt~"):
        # If no chapters file, maybe just create a default one or skip?
        # User is supposed to provide chapters.txt~?
        # Or maybe it's generated?
        # If not found, let's just exit or create a dummy one with start/end?
        print("chapters.txt~ not found. Creating default from start/end frames.")
        chapters = []
    else:
        with open("chapters.txt~", "r") as f:
            chapters = []
            for line in f:
                line = line.strip()
                if line:
                    try:
                        chapters.append(int(line))
                    except ValueError:
                        pass

    chapters = [ch for ch in chapters if ch < end_frame and ch > start_frame]
    chapters = [start_frame] + chapters
    chapters.append(end_frame)

    # dur_counter = 0
    # for i in range( len(chapters) - 1 ):
    #     dur_counter += chapters[i+1] - chapters[i]

    # print duration
    # print dur_counter

    with open("chapters.txt", "w") as f_out:
        for ch in chapters:
            f_out.write("%d\n" % (ch))

    return

if __name__ == "__main__":
    main()
