import sys
import os
import os.path
import xml.etree.ElementTree as et

PROJECTS_DIR_NAME = "projects"

def main():
    if len(sys.argv) < 2:
        print("Usage: python 01_1_new-project.py <path_to_movie_file>")
        return

    movie_path_arg = sys.argv[1]
    movie_path, movie_file = os.path.split(movie_path_arg)

    # Base directory where the script is located
    base_dir = os.path.dirname(os.path.abspath(__file__))

    project_dir_name = os.path.splitext(movie_file)[0]
    project_path = os.path.join(base_dir, PROJECTS_DIR_NAME, project_dir_name)

    try:
        os.makedirs(project_path, exist_ok=True)
    except OSError as e:
        print(f"Error creating directory {project_path}: {e}")
        return

    # generate project xml file:
    root = et.Element("movie")
    # Store absolute path to the movie so subsequent scripts can find it
    root.set("path", os.path.abspath(movie_path_arg))

    # wrap and save
    tree = et.ElementTree(root)
    xml_path = os.path.join(project_path, "project.xml")
    tree.write(xml_path, encoding="utf-8", xml_declaration=True)

    print("don't forget to crop / remove any black borders!")
    print(f"Project created at: {project_path}")

    return

if __name__ == "__main__":
    main()
