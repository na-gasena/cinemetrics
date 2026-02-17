import sys
import matplotlib
matplotlib.use('Agg') # Non-interactive backend
import matplotlib.pyplot as plt
import wave
import scipy.io.wavfile
import numpy as np
import numpy.fft
import math
import xml.etree.ElementTree as et
import os
import os.path

from lib import smooth

def main():
    if len(sys.argv) < 2:
        print("Usage: python 05_2_audio.py <project_dir>")
        return

    project_dir = sys.argv[1]
    os.chdir(project_dir)

    if not os.path.exists("project.xml"):
        print("project.xml not found")
        return

    tree = et.parse("project.xml")
    movie = tree.getroot()
    fps = float( movie.attrib.get("fps", 24.0) )

    file = "audio_trimmed.wav"
    if not os.path.exists(file):
        print(f"{file} not found")
        return

    print(file)

    try:
        rate, data = scipy.io.wavfile.read(file)
    except Exception as e:
        print(f"Error reading wav: {e}")
        return

    print(f"{rate} hz")

    # Handle stereo/mono
    if data.ndim > 1:
        # Take average or just one channel?
        # RMS of average?
        data = np.mean(data, axis=1)

    chunk = int(rate / 8) # 1/8th of a second?
    if chunk == 0: chunk = 1

    # Max value for normalization
    # data is likely int16 or float
    if data.dtype == np.int16:
        max_val = 32768.0
    elif data.dtype == np.int32:
        max_val = 2147483648.0
    else:
        max_val = np.max(np.abs(data))
        if max_val == 0: max_val = 1.0

    data_db = []
    data_rms = []

    num_chunks = int(len(data) / chunk)

    for i in range(num_chunks):
        values = data[i*chunk : (i+1)*chunk].astype(float)

        # Normalize
        values = values / max_val

        # RMS
        sq = np.power(values, 2)
        rms = np.sqrt(np.mean(sq))
        data_rms.append(rms)

        # dB
        # Avoid log10(0)
        db = 20 * np.log10(1e-20 + rms)
        data_db.append(db)

    data_db = np.array(data_db)

    if len(data_db) == 0:
        print("No audio data extracted")
        return

    # Smoothing
    # window_len needs to be int and >= 3
    win_len = int(rate / (fps*3))
    if win_len < 3: win_len = 3
    if win_len % 2 == 0: win_len += 1

    if len(data_db) < win_len:
        win_len = len(data_db)
        if win_len % 2 == 0: win_len -= 1

    if win_len < 3:
         smooth_db = data_db
         smooth_db = np.maximum(smooth_db/60.0 + 1, 0)
    else:
         smooth_db = 1 + smooth(data_db, window_len=win_len) / 60.0
         smooth_db = np.maximum(smooth_db, 0)

    # Save to file
    with open("smooth_audio.txt", "w") as f_out:
        for item in smooth_db:
            f_out.write("%f\n" % float(item))

    # Plot
    plt.figure()
    plt.ylim(0, 1)
    plt.plot(smooth_db, "g-")
    plt.savefig("audio_plot.png")
    print("Saved audio_plot.png")

if __name__ == "__main__":
    main()
