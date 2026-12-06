#!/bin/bash
# Launch an extracted Krita AppImage headless under Xvfb with an ISOLATED profile (does not touch other Krita/XDG config).
# usage: KT=/workspace/krita-tools ./run-krita.sh &      (KT holds squashfs-root/, xdg/, kphome/, ws/)
# Generalised from /workspace/krita-tools/run-krita.sh (Krita 5.3.5; the bundled Python is 3.13 - adjust if your AppImage differs).
KT=${KT:-/workspace/krita-tools}; cd "$KT"
PYV=$(ls squashfs-root/usr/lib | rg -o '^python3\.[0-9]+' | head -1)
export PYTHONHOME=$PWD/squashfs-root/usr PYTHONPATH=$PWD/squashfs-root/usr/lib/$PYV/site-packages:$PWD/squashfs-root/usr/lib/krita-python-libs
export FONTCONFIG_FILE=/etc/fonts/fonts.conf
export XDG_DATA_HOME=$PWD/xdg/data XDG_CONFIG_HOME=$PWD/xdg/config KRITAPILOT_HOME=$PWD/kphome KRITAPILOT_WORKSPACE=$PWD/ws QT_QPA_PLATFORM=xcb
exec xvfb-run -a -s "-screen 0 1920x1080x24" ./squashfs-root/AppRun --nosplash "$@"
