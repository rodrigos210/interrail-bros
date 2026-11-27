#!/usr/bin/env python3
"""
Direct TFT probe: talks to the display by bit-banging the pins (no kernel driver,
no SPI peripheral), so it works even if the overlay/SPI setup is wrong.

Before running:  SPI and the borgestft overlay must be OFF in config.txt (see README_probe).
Run:             sudo python3 tft_probe.py
"""
import time
import lgpio

# BCM pin numbers (same wiring as the overlay)
CS, DC, RST, MOSI, SCK, MISO = 8, 24, 25, 10, 11, 9

h = lgpio.gpiochip_open(0)
for p in (CS, DC, RST, MOSI, SCK):
    lgpio.gpio_claim_output(h, p, 0)
lgpio.gpio_claim_input(h, MISO)
w = lambda p, v: lgpio.gpio_write(h, p, v)

w(CS, 1); w(SCK, 0)

def send_byte(b):
    for i in range(7, -1, -1):
        w(MOSI, (b >> i) & 1)
        w(SCK, 1)
        w(SCK, 0)

def read_bits(n):
    v = 0
    for _ in range(n):
        w(SCK, 1)
        v = (v << 1) | lgpio.gpio_read(h, MISO)
        w(SCK, 0)
    return v

def cmd(c, *data):
    w(CS, 0)
    w(DC, 0); send_byte(c)
    w(DC, 1)
    for d in data:
        send_byte(d)
    w(CS, 1)

def read_reg(c, nbits):
    w(CS, 0)
    w(DC, 0); send_byte(c)
    w(DC, 1)
    v = read_bits(nbits)
    w(CS, 1)
    return v

def reset():
    w(RST, 1); time.sleep(0.01)
    w(RST, 0); time.sleep(0.02)
    w(RST, 1); time.sleep(0.15)

def wait(msg):
    input(f"\n>>> {msg}\n    Look at the screen, then press ENTER... ")

# ---------------------------------------------------------------- 1. ID read
reset()
print("=== 1. Reading chip ID (needs SDO/MISO wired to pin 21) ===")
KNOWN = {0x9488: "ILI9488", 0x9486: "ILI9486", 0x9341: "ILI9341",
         0x7796: "ST7796", 0x9481: "ILI9481"}
raw_d3 = read_reg(0xD3, 40)
raw_04 = read_reg(0x04, 33)
print(f"  0xD3 raw: {raw_d3:010x}   0x04 raw: {raw_04:09x}")
found = None
for shift in range(0, 25):
    v = (raw_d3 >> shift) & 0xFFFF
    if v in KNOWN:
        found = KNOWN[v]; break
if found:
    print(f"  -> Chip looks like: {found}")
elif raw_d3 in (0, (1 << 40) - 1):
    print("  -> No answer (all 0s/1s). Normal if SDO isn't wired, or MISO not readable on this module.")
else:
    print("  -> Got data but no known ID; send this output to Claude.")

# ---------------------------------------------------------------- 2. black test
print("\n=== 2. Chip-independent test: 'all pixels OFF' ===")
reset()
cmd(0x11); time.sleep(0.15)     # sleep out
cmd(0x29); time.sleep(0.05)     # display on
cmd(0x22)                       # all pixels off -> screen should go BLACK
wait("Did the screen turn BLACK (or very dark)? If yes, the Pi IS talking to the panel.")
cmd(0x23)                       # all pixels on -> WHITE
wait("Did it turn WHITE now?")
cmd(0x13)                       # back to normal mode

# ---------------------------------------------------------------- 3. colour tests
def square(colmod, pixel_bytes, label):
    reset()
    cmd(0x11); time.sleep(0.15)
    cmd(0x3A, colmod)
    cmd(0x36, 0x48)
    cmd(0x29); time.sleep(0.05)
    x0, y0, size = 100, 100, 60
    cmd(0x2A, 0, x0, 0, x0 + size - 1)
    cmd(0x2B, 0, y0, 0, y0 + size - 1)
    w(CS, 0); w(DC, 0); send_byte(0x2C); w(DC, 1)
    for _ in range(size * size):
        for b in pixel_bytes:
            send_byte(b)
    w(CS, 1)
    wait(f"[{label}] Do you see a RED square (on noise/garbage is OK)?")

print("\n=== 3. Colour format tests (each draws a small red square, takes a few seconds) ===")
square(0x66, (0xFC, 0x00, 0x00), "A: 18-bit colour = ILI9488")
square(0x55, (0xF8, 0x00),       "B: 16-bit colour = ILI9486 / ST7796 / ILI9341")

lgpio.gpiochip_close(h)
print("\nDone. Send Claude: the ID line and your answers for tests 2, A and B.")
