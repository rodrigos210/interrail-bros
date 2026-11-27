# Display probe

1. Turn the overlay and SPI off (the probe drives the pins itself):

       sudo sed -i 's/^dtoverlay=borgestft-ili9488/#dtoverlay=borgestft-ili9488/' /boot/firmware/config.txt
       sudo sed -i 's/^dtparam=spi=on/#dtparam=spi=on/' /boot/firmware/config.txt
       sudo reboot

2. After reboot:

       sudo apt-get install -y python3-lgpio
       sudo python3 ~/display/tft_probe.py

3. To go back to the driver afterwards:

       sudo sed -i 's/^#dtoverlay=borgestft-ili9488/dtoverlay=borgestft-ili9488/' /boot/firmware/config.txt
       sudo sed -i 's/^#dtparam=spi=on/dtparam=spi=on/' /boot/firmware/config.txt
       sudo reboot
