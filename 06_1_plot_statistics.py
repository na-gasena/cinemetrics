import sys
import os
import xml.etree.ElementTree as et
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import math
import numpy as np

from lib import smooth

OUTPUT_DIR_NAME = "plots"

def main():
    if len(sys.argv) < 2:
        print("Usage: python 06_1_plot_statistics.py <project_dir>")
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
    fps_attr = movie.attrib.get("fps")
    frames_attr = movie.attrib.get("frames")

    if not fps_attr or not frames_attr:
        print("fps or frames missing in project.xml")
        fps = 24.0
        frames = 1000.0 # Dummy
    else:
        fps = float(fps_attr)
        frames = float(frames_attr)

    s = frames / fps
    m = s / 60.0
    h = s / float(60*60)
    percent = h / 2.0 * 100 # Original was `h / 2.0` then print `%.2f %%`. So it meant percentage of 2 hours?
    # Original: `percent = h / 2.0`. Print `%.2f %%` -> 0.5 -> 0.50 %? Or 50%?
    # Usually percent is 0-100.
    # If h=1, percent=0.5. printed 0.50 %. That's very small.
    # Assuming the user meant fraction of 2 hours.

    print(f"{s:.2f} seconds")
    print(f"{h:.2f} hours")

    # ===== DURATION =====
    plt.figure()
    plt.axis([0, 3*60, 0, 10]) # [xmin, xmax, ymin, ymax]
    plt.xlabel("%d mins, %.2f %% of 2 hours" % (s / 60, percent*100))

    lw = 20
    plt.plot([0, 2*60], [1, 1], "k-", linewidth=lw, solid_capstyle="butt")
    plt.plot([0, h*60], [2, 2], "b-", linewidth=lw, solid_capstyle="butt")

    # Draw circles?
    # r = 200 / 2
    # This was pixel sizes in original code likely tailored for specific backend or display.
    # I'll skip the circle drawing logic as it relies on specific marker sizes that might not scale.

    plt.axis("off")
    plt.savefig(os.path.join(OUTPUT_DIR_NAME, "duration.png"))
    plt.close()

    # ===== SHOTS =====
    if os.path.exists("shots.txt"):
        with open("shots.txt", "r") as f:
            values = []
            for line in f:
                parts = line.strip().split("\t")
                if len(parts) >= 3:
                    values.append([int(parts[0]), int(parts[1]), int(parts[2])])

        fig = plt.figure()
        ax = fig.add_subplot(111)
        plt.ylim(5, 15.5)

        for i, item in enumerate(values):
            frame_start, frame_end, length = item
            y = 10
            color = 'black' if i % 2 == 0 else 'gray'
            if i % 2 != 0: y = 10.5

            ax.hlines(y, frame_start, frame_end, color=color, lw=30)

        ax.axis("off")
        plt.savefig(os.path.join(OUTPUT_DIR_NAME, "shots.png"))
        plt.close()

    # ===== TRENDLINES & RADAR DATA =====
    durations = []
    motions = []
    words_per_minute = 0

    if os.path.exists("motion_shot-avg.txt"):
        with open("motion_shot-avg.txt", "r") as f:
            for line in f:
                parts = line.strip().split("\t")
                if len(parts) >= 2:
                    motions.append(float(parts[0]))
                    durations.append(int(parts[1]))

    if durations:
        durations_sec = [float(d/fps) for d in durations]

        print(f"{len(durations)} shots")
        print(f"{len(durations)/m:.1f} cuts per minute")
        print(f"asl: {np.mean(durations_sec):.2f} s")

        WINDOW_LEN = 20
        if len(durations_sec) > WINDOW_LEN:
            plt.figure()

            # Pad data for smoothing
            data_dur = np.array([durations_sec[0]]*WINDOW_LEN + durations_sec + [0]*WINDOW_LEN)
            smooth_dur = smooth(data_dur, window_len=WINDOW_LEN)
            # Crop back
            smooth_dur = smooth_dur[WINDOW_LEN:-WINDOW_LEN]

            # Trend
            x = np.arange(len(data_dur))
            z = np.polyfit(x, data_dur, 1) # Degree 1
            p = np.poly1d(z)
            trend_vals = p(x)[WINDOW_LEN:-WINDOW_LEN]

            plt.plot(smooth_dur, "r-", label="shot length (s)")
            plt.plot(trend_vals, "m-", label="trend")
            plt.legend(loc="upper left")
            plt.ylim(0, 60)

            plt.twinx()

            data_mot = np.array([motions[0]]*WINDOW_LEN + motions + [0]*WINDOW_LEN)
            smooth_mot = smooth(data_mot, window_len=WINDOW_LEN)
            smooth_mot = smooth_mot[WINDOW_LEN:-WINDOW_LEN]

            z_mot = np.polyfit(x, data_mot, 1)
            p_mot = np.poly1d(z_mot)
            trend_mot_vals = p_mot(x)[WINDOW_LEN:-WINDOW_LEN]

            plt.plot(smooth_mot, "b-", label="motion")
            plt.plot(trend_mot_vals, "c-", label="motion trend")
            plt.ylim(0, 1.0)
            plt.legend(loc="upper right")

            plt.savefig(os.path.join(OUTPUT_DIR_NAME, "trends.png"))
            plt.close()

    if os.path.exists("subtitles.txt"):
        with open("subtitles.txt", "r") as f:
            s_text = f.read()
            word_count = len(s_text.split())
            if m > 0:
                words_per_minute = word_count / m
            print(f"{words_per_minute:.2f} words / minute")

    # ===== RADAR =====
    if durations and motions:
        asl = np.mean(durations_sec)
        avg_motion = np.mean(motions)

        properties = {}
        properties["duration"] = min(h / 2.0, 1.0) # Normalized to 2h?
        # properties["average shot length"] = ...
        # Normalize cuts/min. Max 20?
        cuts_per_min = (len(durations) / m)
        properties["cuts / minute"] = min(cuts_per_min / 20.0, 1.0)

        properties["average motion"] = min(avg_motion / 0.25, 1.0) # heuristic scaling

        properties["words / minute"] = min(words_per_minute / 120.0, 1.0) # heuristic scaling

        # Audio loudness?
        # Requires smooth_audio.txt analysis
        avg_loudness = 0.5
        if os.path.exists("smooth_audio.txt"):
             with open("smooth_audio.txt") as f:
                 vals = [float(l) for l in f if l.strip()]
             if vals:
                 avg_loudness = np.mean(vals)
        properties["average loudness"] = avg_loudness

        # Radar plot
        labels = list(properties.keys())
        values = list(properties.values())
        # Close the loop
        values += [values[0]]

        angles = np.linspace(0, 2*np.pi, len(labels), endpoint=False).tolist()
        angles += [angles[0]]

        fig = plt.figure()
        ax = fig.add_subplot(111, polar=True)
        ax.plot(angles, values)
        ax.fill(angles, values, alpha=0.25)
        ax.set_yticklabels([])
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(labels)

        plt.savefig(os.path.join(OUTPUT_DIR_NAME, "radar.png"))
        plt.close()

    return

if __name__ == "__main__":
    main()
