import sys
import scipy.io.wavfile
import xml.etree.ElementTree as et
import os
import os.path

def main():
    if len(sys.argv) < 2:
        print("Usage: python 05_1_trim-audio.py <project_dir>")
        return

    project_dir = sys.argv[1]
    os.chdir(project_dir)

    if not os.path.exists("project.xml"):
        print("project.xml not found")
        return

    tree = et.parse("project.xml")
    movie = tree.getroot()
    path = movie.attrib["path"] # Path to movie file

    # Audio file is expected to be in project dir as "audio.wav"
    # Or in the same dir as movie?
    # Original code: `path = os.path.dirname(path); os.chdir(path); file = os.path.join(path, "audio.wav")`
    # It expects `audio.wav` to be in the folder where the movie file is.
    # And it outputs `audio_trimmed.wav` there.
    # This seems wrong if we want to keep project artifacts in `project_dir`.
    # But I should follow original logic if possible, or improve it.
    # If the user extracts audio, they likely put it somewhere.
    # Since I am "fixing" it, I will look for `audio.wav` in `project_dir` first, then movie dir.

    audio_file = "audio.wav"
    if not os.path.exists(audio_file):
        # Check movie dir
        movie_dir = os.path.dirname(path)
        candidate = os.path.join(movie_dir, "audio.wav")
        if os.path.exists(candidate):
            audio_file = candidate
        else:
            print("audio.wav not found. Please extract audio to project directory.")
            # Create a dummy audio file for testing if it doesn't exist?
            # Or just return.
            return

    try:
        rate, data = scipy.io.wavfile.read(audio_file)
    except Exception as e:
        print(f"Error reading audio: {e}")
        return

    print(f"{rate} hz")

    fps_attr = movie.attrib.get("fps")
    if not fps_attr:
        # Try to detect FPS?
        # Assuming 25 or 24 if not set.
        fps = 24.0
    else:
        fps = float(fps_attr)

    start_frame = int( movie.attrib.get("start_frame", 0) )
    end_frame = int( movie.attrib.get("end_frame", 0) )

    if end_frame == 0:
        end_frame = int(len(data) / rate * fps)

    trim_from_sec = start_frame / fps
    trim_to_sec = end_frame / fps

    # Sample indices
    idx_start = int(trim_from_sec * rate)
    idx_end = int(trim_to_sec * rate)

    # Trim
    trimmed_data = data[idx_start:idx_end]

    out_file = "audio_trimmed.wav"
    scipy.io.wavfile.write(out_file, rate, trimmed_data)
    print(f"Trimmed audio saved to {out_file} ({trim_from_sec:.2f}s to {trim_to_sec:.2f}s)")

if __name__ == "__main__":
    main()
