# options.py
# Short command-line options, e.g.:
#
#   python3 main.py                     PC, normal start
#   python3 main.py pv                  PC window showing exactly the 480x320 handheld picture
#   sudo python3 main.py hh             handheld (HDMI if a screen is plugged in, else built-in panel)
#   sudo python3 main.py hdmi lvl=map   handheld on an external monitor, start on the map
#   sudo python3 main.py panel lvl=3 fps
#
#   hh          handheld mode (Pi)
#   hdmi        handheld, force the HDMI monitor        (implies hh)
#   panel       handheld, force the built-in screen     (implies hh)
#   pv          PC preview at the handheld's 480x320
#   lvl=map     start on the map;  lvl=1..9  start in that level
#   fps         print frames per second
#   scale=N     PC window size multiplier (default 4)
#   sync        panel: send frames one by one (slower; for debugging)
#   help        show this text
#
# The old long environment variables (INTERRAIL_HANDHELD=1, ...) still work.

import os
import sys

_HELP = __doc__ if __doc__ else ""


def _env(name):
    return os.environ.get(name, "").strip().lower()


def _parse(argv):
    flags, values = set(), {}
    for arg in argv:
        arg = arg.strip().lower().lstrip("-")
        if "=" in arg:
            k, v = arg.split("=", 1)
            values[k] = v
        elif arg:
            flags.add(arg)
    return flags, values


_flags, _values = _parse(sys.argv[1:])

if "help" in _flags or "h" in _flags:
    with open(__file__) as f:
        print("".join(l[2:] if l.startswith("# ") else "\n" for l in f.readlines()[1:21]))
    sys.exit(0)

KNOWN_FLAGS = {"hh", "hdmi", "panel", "pv", "fps", "sync"}
KNOWN_VALUES = {"lvl", "scale"}
for _u in sorted((_flags - KNOWN_FLAGS) | (set(_values) - KNOWN_VALUES)):
    print(f"[options] unknown option '{_u}' ignored (try: python3 main.py help)")

# Where frames go on the handheld: "auto" (HDMI if plugged in), "hdmi" or "panel"
if "hdmi" in _flags:
    OUTPUT = "hdmi"
elif "panel" in _flags or _env("INTERRAIL_OUTPUT") == "panel":
    OUTPUT = "panel"
else:
    OUTPUT = "auto"

HANDHELD = "hh" in _flags or OUTPUT != "auto" or _env("INTERRAIL_HANDHELD") == "1"
PREVIEW = "pv" in _flags or _env("INTERRAIL_PREVIEW") == "1"
SHOW_FPS = "fps" in _flags or _env("INTERRAIL_FPS") == "1"
FORCE_SYNC = "sync" in _flags or _env("INTERRAIL_SYNC") == "1"
START_AT = _values.get("lvl", _env("INTERRAIL_START"))

try:
    SCALE = int(_values.get("scale", _env("INTERRAIL_SCALE") or 0)) or None
except ValueError:
    SCALE = None
