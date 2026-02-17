import cv2
import numpy
import math

def skip_frames(cap, movie):
    cap.read() # why exactly do I need to skip the first one?

    # skip frames in the beginning (credits, etc), if neccessary
    if "start_frame" in movie.attrib:
        start_frame = int( movie.attrib["start_frame"] )
        start_frame -= 1
        print("skipping", start_frame, "frames")
        for i in range(start_frame):
            cap.read()

def smooth(x, window_len=11, window='hanning'):
    """smooth the data using a window with requested size.

    This method is based on the convolution of a scaled window with the signal.
    The signal is prepared by introducing reflected copies of the signal
    (with the window size) in both ends so that transient parts are minimized
    in the begining and end part of the output signal.

    input:
        x: the input signal
        window_len: the dimension of the smoothing window; should be an odd integer
        window: the type of window from 'flat', 'hanning', 'hamming', 'bartlett', 'blackman'
            flat window will produce a moving average smoothing.

    output:
        the smoothed signal

    example:

    t=linspace(-2,2,0.1)
    x=sin(t)+randn(len(t))*0.1
    y=smooth(x)

    see also:

    numpy.hanning, numpy.hamming, numpy.bartlett, numpy.blackman, numpy.convolve
    scipy.signal.lfilter

    TODO: the window parameter could be the window itself if an array instead of a string
    """

    if x.ndim != 1:
        raise ValueError("smooth only accepts 1 dimension arrays.")

    if x.size < window_len:
        raise ValueError("Input vector needs to be bigger than window size.")

    if window_len < 3:
        return x

    if not window in ['flat', 'hanning', 'hamming', 'bartlett', 'blackman']:
        raise ValueError("Window is on of 'flat', 'hanning', 'hamming', 'bartlett', 'blackman'")

    s = numpy.r_[2*x[0]-x[window_len-1::-1],x,2*x[-1]-x[-1:-window_len:-1]]

    if window == 'flat': #moving average
        w = numpy.ones(window_len,'d')
    else:
        # w = eval('numpy.'+window+'(window_len)')
        w = getattr(numpy, window)(window_len)

    y = numpy.convolve(w/w.sum(), s, mode='same')
    return y[window_len:-window_len+1]


def hls_sort_key(item):
    # item structure seems to be [ (H, L, S), ... ] based on original code `a = a[0]`
    # Original logic:
    # if a[1] > b[1]: return 1 (L)
    # else if equal: check H (a[0])
    # else if equal: check S (a[2])

    # So the sort order is L, H, S.
    val = item[0]
    return (val[1], val[0], val[2])

def timecode_to_seconds(tc):
    # 00:12:34,567
    h = int(tc[0:2])
    m = int(tc[3:5])
    s = int(tc[6:8])
    milli = int(tc[-3:])
    return (milli/1000.0) + s + (m*60) + (h*60*60)


def seconds_to_timecode(s):
    h = int(math.floor(float(s) / (60*60)))
    m = int(math.floor(float(s) % (60*60)) / 60)
    s = s - (m*60) - (h*60*60)

    h_str = str(h)
    if h < 10: h_str = "0" + h_str

    m_str = str(m)
    if m < 10: m_str = "0" + m_str

    s_str = str(s)
    if s < 10: s_str = "0" + s_str

    s_str = s_str.replace('.', ',')[:6]
    s_str = s_str + (6 - len(s_str)) * "0"

    return h_str + ":" + m_str + ":" + s_str
