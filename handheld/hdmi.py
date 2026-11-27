# handheld/hdmi.py
# Finds a connected HDMI screen, so the handheld can play on a TV/monitor
# at 60 fps through the Pi's GPU instead of the slow SPI panel.

import glob
import os


def find_connected_hdmi(drm_dir="/sys/class/drm"):
    """Number N of the /dev/dri/cardN that has an HDMI screen plugged in, or None."""
    for status in sorted(glob.glob(os.path.join(drm_dir, "card*-HDMI-A-*", "status"))):
        try:
            with open(status) as f:
                if f.read().strip() == "connected":
                    name = os.path.basename(os.path.dirname(status))   # card1-HDMI-A-1
                    return int(name.split("-")[0][len("card"):])
        except (OSError, ValueError):
            continue
    return None


def find_any_hdmi(drm_dir="/sys/class/drm"):
    """Card number of any HDMI output, connected or not (for forcing HDMI)."""
    for path in sorted(glob.glob(os.path.join(drm_dir, "card*-HDMI-A-*"))):
        try:
            return int(os.path.basename(path).split("-")[0][len("card"):])
        except ValueError:
            continue
    return None
