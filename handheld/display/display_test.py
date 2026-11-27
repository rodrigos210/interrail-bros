#!/usr/bin/env python3
"""
Find out how pygame can draw on the SPI panel, and how fast.
Run ON THE PI:   sudo python3 display_test.py
Tries two ways and reports which works + frames per second.
"""
import os, sys, time

W, H = 480, 320
SECONDS = 5


def animate(draw_frame, flush, label):
    import pygame
    surf = pygame.Surface((W, H))
    font = pygame.font.Font(None, 48)
    frames, t0 = 0, time.time()
    while time.time() - t0 < SECONDS:
        x = int((time.time() - t0) * 120) % (W - 60)
        surf.fill((30, 30, 60))
        pygame.draw.rect(surf, (220, 40, 40), (x, 120, 60, 60))     # moving RED square
        surf.blit(font.render(label, True, (255, 255, 255)), (20, 20))
        draw_frame(surf)
        flush()
        frames += 1
    fps = frames / (time.time() - t0)
    print(f"  -> {label}: {fps:.1f} fps")
    return fps


# ---------------------------------------------------------------- way 1
def try_sdl_kmsdrm():
    print("\n=== Way 1: pygame/SDL kmsdrm (simplest, if it works) ===")
    os.environ["SDL_VIDEODRIVER"] = "kmsdrm"
    os.environ.setdefault("SDL_KMSDRM_DEVICE_INDEX", "0")   # card0 = the SPI panel
    import pygame
    pygame.init()
    try:
        screen = pygame.display.set_mode((W, H), pygame.FULLSCREEN)
    except pygame.error as e:
        print(f"  failed: {e}")
        pygame.quit()
        return None
    print(f"  opened display {screen.get_size()} with driver {pygame.display.get_driver()}")
    fps = animate(lambda s: screen.blit(s, (0, 0)), pygame.display.flip, "SDL kmsdrm")
    pygame.quit()
    return fps


# ---------------------------------------------------------------- way 2
def try_dumb_buffer():
    print("\n=== Way 2: draw off-screen, copy frames into the panel (pykms) ===")
    try:
        import pykms
    except ImportError:
        print("  pykms missing: sudo apt-get install -y python3-kms++")
        return None
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    import pygame
    pygame.init()

    card = pykms.Card("/dev/dri/card0")
    res = pykms.ResourceManager(card)
    conn = res.reserve_connector()
    crtc = res.reserve_crtc(conn)
    mode = conn.get_default_mode()
    print(f"  panel mode {mode.hdisplay}x{mode.vdisplay}")
    try:
        fmt = pykms.PixelFormat.XRGB8888
    except AttributeError:
        fmt = "XR24"
    # two buffers, flipped each frame: every flip tells the driver to send the frame
    fbs = [pykms.DumbFramebuffer(card, mode.hdisplay, mode.vdisplay, fmt) for _ in range(2)]
    def flat_view(fb):
        """Panel memory as a flat byte view (pykms returns a 2D/3D memoryview)."""
        m = memoryview(fb.map(0))
        try:
            return m.cast("B")
        except TypeError:
            import numpy as np
            return memoryview(np.asarray(m).reshape(-1))

    maps = [flat_view(fb) for fb in fbs]
    stride = fbs[0].stride(0) if hasattr(fbs[0], "stride") else W * 4
    print(f"  buffer: {len(maps[0])} bytes, stride {stride} (row = {W * 4})")
    crtc.set_mode(conn, fbs[0], mode)
    state = {"i": 0}

    def draw(surf):
        data = pygame.image.tobytes(surf, "BGRA")       # = XRGB8888 in memory
        m = maps[state["i"]]
        row = W * 4
        if stride == row:
            m[:len(data)] = data
        else:                                            # padded rows
            for y in range(H):
                m[y * stride:y * stride + row] = data[y * row:(y + 1) * row]

    def flush():
        crtc.set_mode(conn, fbs[state["i"]], mode)
        state["i"] ^= 1

    fps = animate(draw, flush, "pykms buffer")
    pygame.quit()
    return fps


if __name__ == "__main__":
    if os.geteuid() != 0:
        sys.exit("Run with sudo")
    r1 = try_sdl_kmsdrm()
    r2 = None if r1 else try_dumb_buffer()
    print("\n=== RESULT ===")
    if r1:   print(f"Way 1 works ({r1:.1f} fps): the game can use SDL directly.")
    elif r2: print(f"Way 2 works ({r2:.1f} fps): the game needs the copy-to-panel backend.")
    else:    print("Neither worked; send Claude the whole output.")
