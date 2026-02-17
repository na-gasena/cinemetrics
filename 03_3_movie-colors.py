import cv2
import os
import sys
import numpy as np
import math

# Difference function using Lab space
def difference(a, b):
    # a, b are (B, G, R) tuples
    # Convert to numpy array for cvtColor
    c1 = np.array([[[a[0], a[1], a[2]]]], dtype=np.uint8) # BGR
    c2 = np.array([[[b[0], b[1], b[2]]]], dtype=np.uint8)

    l1 = cv2.cvtColor(c1, cv2.COLOR_BGR2Lab).astype(float)
    l2 = cv2.cvtColor(c2, cv2.COLOR_BGR2Lab).astype(float)

    # Euclidean distance
    dist = np.linalg.norm(l1 - l2)
    return dist

def sort_by_distance(colors):
    # colors is list of (B, G, R) tuples
    if not colors:
        return []

    # Find darkest color (lowest L in HLS or just sum?)
    # Original code used HLS L channel.
    # We can convert all to HLS to find darkest.

    def get_lightness(c):
        # c is BGR
        mat = np.array([[[c[0], c[1], c[2]]]], dtype=np.uint8)
        hls = cv2.cvtColor(mat, cv2.COLOR_BGR2HLS)
        return hls[0,0,1] # L channel

    root = colors[0]
    min_l = get_lightness(root)

    for color in colors[1:]:
        l = get_lightness(color)
        if l < min_l:
            root = color
            min_l = l

    stack = list(colors)
    stack.remove(root)
    sorted_colors = [root]

    while stack:
        last = sorted_colors[-1]
        # Find closest in stack
        closest = stack[0]
        min_dist = difference(closest, last)

        for clr in stack[1:]:
            d = difference(clr, last)
            if d < min_dist:
                closest = clr
                min_dist = d

        stack.remove(closest)
        sorted_colors.append(closest)

    return sorted_colors

WIDTH = 1000
OUTPUT_DIR_NAME = "shot_colors"

def main():
    if len(sys.argv) < 2:
        print("Usage: python 03_3_movie-colors.py <project_dir>")
        return

    project_dir = sys.argv[1]
    os.chdir(project_dir)

    result_path = os.path.join(OUTPUT_DIR_NAME, "result.png")
    if not os.path.exists(result_path):
        print("result.png not found")
        return

    img_orig = cv2.imread(result_path)
    if img_orig is None:
        print("Failed to read result.png")
        return

    print("Quantizing colors to 10...")
    # cv2.kmeans
    # Flatten
    data = img_orig.reshape((-1, 3)).astype(np.float32)
    K = 10
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
    # Use random centers
    ret, label, center = cv2.kmeans(data, K, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)

    # center has the K colors (BGR)
    centers_uint8 = np.uint8(center)

    # Reconstruct quantized image (optional, for visualization)
    res = center[label.flatten()]
    result_quant = res.reshape((img_orig.shape))
    result_quant = result_quant.astype(np.uint8)
    # cv2.imwrite("result_quant.png", result_quant) # Optional

    # Count occurrences
    # label is array of indices (0 to K-1)
    # count labels
    counts = np.bincount(label.flatten())

    # Get the colors
    # centers_uint8[i] is color for label i

    colors_map = {} # color_tuple -> count
    for i in range(K):
        color = tuple(centers_uint8[i]) # (B, G, R)
        colors_map[color] = counts[i]

    colors = list(colors_map.keys())

    print("Sorting colors...")
    sorted_colors = sort_by_distance(colors)

    px_count = img_orig.shape[0] * img_orig.shape[1]

    print("Building image...")
    output_img = np.zeros((WIDTH, WIDTH, 3), dtype=np.uint8)

    x_pos = 0
    for color in sorted_colors:
        count = colors_map[color]
        l = count / float(px_count)
        l_pixels = int(math.ceil(l * WIDTH))

        end_pos = min(x_pos + l_pixels, WIDTH)
        if end_pos > x_pos:
            output_img[:, x_pos:end_pos] = color

        x_pos += l_pixels
        if x_pos >= WIDTH:
            break

    print("Saving...")
    cv2.imwrite(os.path.join(OUTPUT_DIR_NAME, "_RESULT.png"), output_img)

    # Save colors.txt
    # Format: B, G, R, counter (width in pixels in _RESULT.png?)
    # Original code iterates pixels of `output_img_rgb` (BGR)
    # And merges consecutive same pixels.
    # Since we built it from bands, we can just iterate `sorted_colors`.

    # Wait, original format: `last_px[2], last_px[1], last_px[0]` -> R, G, B?
    # Original `cv.Get1D` returns BGR (OpenCV default).
    # So `last_px[0]` is B, `[1]` is G, `[2]` is R.
    # Writes: `R, G, B, counter`.

    with open("colors.txt", "w") as f:
        # Re-iterate to calculate exact pixel widths used in image
        x_pos = 0
        for color in sorted_colors:
            count = colors_map[color]
            l = count / float(px_count)
            l_pixels = int(math.ceil(l * WIDTH))

            # Clip
            if x_pos + l_pixels > WIDTH:
                l_pixels = WIDTH - x_pos

            if l_pixels > 0:
                 # color is BGR
                 f.write("%d, %d, %d, %d\n" % (int(color[2]), int(color[1]), int(color[0]), l_pixels))

            x_pos += l_pixels
            if x_pos >= WIDTH:
                break

    return

if __name__ == "__main__":
    main()
