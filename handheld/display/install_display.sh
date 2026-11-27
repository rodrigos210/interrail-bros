#!/bin/bash
# Run ON THE PI:  bash install_display.sh
# Builds the ILI9488 firmware + overlay. Does NOT touch config.txt.
set -e
cd "$(dirname "$0")"

echo "== 1. Tools"
sudo apt-get install -y device-tree-compiler git python3 >/dev/null
if [ ! -d "$HOME/panel-mipi-dbi" ]; then
    git clone --depth 1 https://github.com/notro/panel-mipi-dbi "$HOME/panel-mipi-dbi"
fi

echo "== 2. Firmware (init commands) -> /lib/firmware/borgestft.bin"
if [ -f /lib/firmware/borgestft.bin ]; then
    sudo cp /lib/firmware/borgestft.bin /lib/firmware/borgestft.bin.ili9341-backup
fi
python3 "$HOME/panel-mipi-dbi/mipi-dbi-cmd" borgestft.bin borgestft-ili9488.txt
sudo cp borgestft.bin /lib/firmware/borgestft.bin

echo "== 3. Overlay -> /boot/firmware/overlays/borgestft-ili9488.dtbo"
dtc -@ -q -I dts -O dtb -o borgestft-ili9488.dtbo borgestft-ili9488-overlay.dts
sudo cp borgestft-ili9488.dtbo /boot/firmware/overlays/

echo "== 4. Backup config.txt"
sudo cp /boot/firmware/config.txt /boot/firmware/config.txt.before-ili9488
echo
echo "Done. Nothing in config.txt was changed yet."
echo "Current display-related lines in config.txt:"
grep -n -E "spi|mipi|dbi|dtoverlay|dtparam|fbtft|ili" /boot/firmware/config.txt || true
