# handheld/panel.py
# Shows pygame frames on the SPI panel by writing them straight into the
# panel's DRM buffers (SDL can't drive this panel: no GPU path for it).
#
# Speed tricks:
#  * Asynchronous flips: a frame is handed to the kernel and sent over SPI in
#    the background while the game already updates/draws the next one.
#    (Run with the `sync` option to force the old wait-for-every-frame behaviour.)
#  * Direct copy: the pygame frame is copied as-is when its memory layout
#    already matches the panel buffer (no per-frame pixel conversion).
#  * The `fps` option also prints where the time goes.

import glob
import os
import time

import pygame

from options import FORCE_SYNC, SHOW_FPS as SHOW_STATS


def find_panel_card():
    """The /dev/dri/cardN whose driver is the SPI panel (number can change between boots)."""
    for card in sorted(glob.glob("/sys/class/drm/card[0-9]")):
        driver = os.path.realpath(os.path.join(card, "device", "driver"))
        if "panel-mipi-dbi" in os.path.basename(driver):
            return "/dev/dri/" + os.path.basename(card)
    return "/dev/dri/card0"


class Panel:
    def __init__(self, card_path=None):
        import pykms
        self.pykms = pykms

        card_path = card_path or find_panel_card()
        self.card = pykms.Card(card_path)
        res = pykms.ResourceManager(self.card)
        self.conn = res.reserve_connector()
        self.crtc = res.reserve_crtc(self.conn)
        self.mode = self.conn.get_default_mode()
        self.size = (self.mode.hdisplay, self.mode.vdisplay)

        try:
            fmt = pykms.PixelFormat.XRGB8888
        except AttributeError:
            fmt = "XR24"

        # Two buffers: the kernel sends one while we fill the other.
        self.fbs = [pykms.DumbFramebuffer(self.card, *self.size, fmt) for _ in range(2)]
        self.maps = [self._flat(fb) for fb in self.fbs]
        self.stride = self.fbs[0].stride(0) if hasattr(self.fbs[0], "stride") else self.size[0] * 4
        self.index = 0
        self.crtc.set_mode(self.conn, self.fbs[0], self.mode)

        # Asynchronous flips need the atomic API
        self.async_ok = False
        self.pending = False
        if not FORCE_SYNC:
            try:
                self.plane = self.crtc.primary_plane
                self.async_ok = bool(getattr(self.card, "has_atomic", True)) and hasattr(pykms, "AtomicReq")
            except Exception as e:
                print(f"[panel] async flips unavailable ({e}); using sync")

        self.fast_copy = None      # decided on the first frame
        self.t_copy = self.t_wait = 0.0
        self.frames = 0
        self.t_stats = time.perf_counter()
        print(f"[panel] {card_path} {self.size[0]}x{self.size[1]} "
              f"mode={'async' if self.async_ok else 'sync'}")

    @staticmethod
    def _flat(fb):
        m = memoryview(fb.map(0))
        try:
            return m.cast("B")
        except TypeError:
            import numpy as np
            return memoryview(np.asarray(m).reshape(-1))

    # ------------------------------------------------------------ frame data
    def _frame_bytes(self, surface):
        """The frame as XRGB8888 bytes (B,G,R,X in memory), as cheaply as possible."""
        if self.fast_copy is None:
            self.fast_copy = (
                surface.get_bitsize() == 32
                and surface.get_masks()[:3] == (0xFF0000, 0x00FF00, 0x0000FF)
                and surface.get_pitch() == self.size[0] * 4
            )
            print(f"[panel] direct copy: {self.fast_copy}")
        if self.fast_copy:
            try:
                # raw pixels, no conversion (must be released after copying,
                # or the surface stays locked and the next blit fails)
                return memoryview(surface.get_view("0")).cast("B")
            except Exception as e:
                print(f"[panel] direct copy failed ({e}); converting instead")
                self.fast_copy = False
        return memoryview(pygame.image.tobytes(surface, "BGRA"))

    def _write(self, data):
        m = self.maps[self.index]
        row = self.size[0] * 4
        n = row * self.size[1]
        if self.stride == row:
            m[:n] = data[:n]
        else:
            for y in range(self.size[1]):
                m[y * self.stride:y * self.stride + row] = data[y * row:(y + 1) * row]

    # ------------------------------------------------------------ flipping
    def _wait_flip(self):
        """Block until the previous async frame has been sent."""
        while self.pending:
            for _ in self.card.read_events():
                self.pending = False

    def _commit_async(self):
        req = self.pykms.AtomicReq(self.card)
        req.add(self.plane, "FB_ID", self.fbs[self.index].id)
        try:
            req.commit(0, False)
        except TypeError:
            req.commit(0)
        self.pending = True

    def show(self, surface):
        if surface.get_size() != self.size:
            surface = pygame.transform.scale(surface, self.size)

        t0 = time.perf_counter()
        data = self._frame_bytes(surface)

        if self.async_ok and self.pending:
            t1 = time.perf_counter()
            self._wait_flip()                      # previous frame still on the wire
            self.t_wait += time.perf_counter() - t1

        t2 = time.perf_counter()
        try:
            self._write(data)
        finally:
            data.release()                         # unlocks the pygame surface
        self.t_copy += time.perf_counter() - t2

        if self.async_ok:
            try:
                self._commit_async()
            except Exception as e:
                print(f"[panel] async flip failed ({e}); switching to sync")
                self.async_ok = False
                self.pending = False
                self.crtc.set_mode(self.conn, self.fbs[self.index], self.mode)
        else:
            t1 = time.perf_counter()
            self.crtc.set_mode(self.conn, self.fbs[self.index], self.mode)
            self.t_wait += time.perf_counter() - t1
        self.index ^= 1

        if SHOW_STATS:
            self.frames += 1
            now = time.perf_counter()
            if now - self.t_stats >= 2:
                f = self.frames
                print(f"[panel] {'async' if self.async_ok else 'sync'}: "
                      f"copy {self.t_copy / f * 1000:.1f} ms, "
                      f"waiting for SPI {self.t_wait / f * 1000:.1f} ms per frame")
                self.frames, self.t_copy, self.t_wait, self.t_stats = 0, 0.0, 0.0, now
