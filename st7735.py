"""
ST7735S driver for Waveshare 1.8" 160x128 LCD on Raspberry Pi Pico.
Uses framebuf for efficient rendering.
"""

import machine
import time
import framebuf
import struct


# ST7735 commands
_SWRESET = 0x01
_SLPOUT = 0x11
_FRMCTR1 = 0xB1
_FRMCTR2 = 0xB2
_FRMCTR3 = 0xB3
_INVCTR = 0xB4
_PWCTR1 = 0xC0
_PWCTR2 = 0xC1
_PWCTR3 = 0xC2
_PWCTR4 = 0xC3
_PWCTR5 = 0xC4
_VMCTR1 = 0xC5
_INVOFF = 0x20
_MADCTL = 0x36
_COLMOD = 0x3A
_CASET = 0x2A
_RASET = 0x2B
_RAMWR = 0x2C
_GMCTRP1 = 0xE0
_GMCTRN1 = 0xE1
_NORON = 0x13
_DISPON = 0x29


class ST7735:
    def __init__(self, spi, cs, dc, rst, bl, width=160, height=128):
        self.spi = spi
        self.cs = cs
        self.dc = dc
        self.rst = rst
        self.bl = bl
        self.width = width
        self.height = height
        # ST7735S 1.8" has offset: col_start=0, row_start=0 for 160x128
        # Some modules need offsets; Waveshare 1.8" typically needs col=1, row=2
        self.col_offset = 1
        self.row_offset = 2

        # Framebuffer: RGB565, 2 bytes per pixel
        self.buffer = bytearray(width * height * 2)
        self.fb = framebuf.FrameBuffer(self.buffer, width, height, framebuf.RGB565)

        self._init_display()

    def _write_cmd(self, cmd):
        self.cs.value(0)
        self.dc.value(0)
        self.spi.write(bytes([cmd]))
        self.cs.value(1)

    def _write_data(self, data):
        self.cs.value(0)
        self.dc.value(1)
        if isinstance(data, int):
            self.spi.write(bytes([data]))
        else:
            self.spi.write(data)
        self.cs.value(1)

    def _write_cmd_data(self, cmd, data):
        self._write_cmd(cmd)
        self._write_data(data)

    def _init_display(self):
        # Hardware reset
        self.rst.value(1)
        time.sleep_ms(50)
        self.rst.value(0)
        time.sleep_ms(50)
        self.rst.value(1)
        time.sleep_ms(150)

        self._write_cmd(_SWRESET)
        time.sleep_ms(150)

        self._write_cmd(_SLPOUT)
        time.sleep_ms(500)

        # Frame rate control
        self._write_cmd_data(_FRMCTR1, bytes([0x01, 0x2C, 0x2D]))
        self._write_cmd_data(_FRMCTR2, bytes([0x01, 0x2C, 0x2D]))
        self._write_cmd_data(_FRMCTR3, bytes([0x01, 0x2C, 0x2D, 0x01, 0x2C, 0x2D]))

        # Inversion control
        self._write_cmd_data(_INVCTR, bytes([0x07]))

        # Power control
        self._write_cmd_data(_PWCTR1, bytes([0xA2, 0x02, 0x84]))
        self._write_cmd_data(_PWCTR2, bytes([0xC5]))
        self._write_cmd_data(_PWCTR3, bytes([0x0A, 0x00]))
        self._write_cmd_data(_PWCTR4, bytes([0x8A, 0x2A]))
        self._write_cmd_data(_PWCTR5, bytes([0x8A, 0xEE]))

        # VCOM
        self._write_cmd_data(_VMCTR1, bytes([0x0E]))

        self._write_cmd(_INVOFF)

        # MADCTL: Row/col addressing, RGB color order
        # 0x78 = MX + MV + RGB -> landscape 160x128
        self._write_cmd_data(_MADCTL, bytes([0x78]))

        # 16-bit color (RGB565)
        self._write_cmd_data(_COLMOD, bytes([0x05]))

        # Gamma
        self._write_cmd_data(_GMCTRP1, bytes([
            0x02, 0x1C, 0x07, 0x12, 0x37, 0x32, 0x29, 0x2D,
            0x29, 0x25, 0x2B, 0x39, 0x00, 0x01, 0x03, 0x10
        ]))
        self._write_cmd_data(_GMCTRN1, bytes([
            0x03, 0x1D, 0x07, 0x06, 0x2E, 0x2C, 0x29, 0x2D,
            0x2E, 0x2E, 0x37, 0x3F, 0x00, 0x00, 0x02, 0x10
        ]))

        self._write_cmd(_NORON)
        time.sleep_ms(10)

        self._write_cmd(_DISPON)
        time.sleep_ms(100)

        # Turn on backlight
        self.bl.value(1)

    def _set_window(self, x0, y0, x1, y1):
        """Set the drawing window."""
        x0 += self.col_offset
        x1 += self.col_offset
        y0 += self.row_offset
        y1 += self.row_offset
        self._write_cmd(_CASET)
        self._write_data(struct.pack('>HH', x0, x1))
        self._write_cmd(_RASET)
        self._write_data(struct.pack('>HH', y0, y1))
        self._write_cmd(_RAMWR)

    def show(self):
        """Write framebuffer to display."""
        self._set_window(0, 0, self.width - 1, self.height - 1)
        self.cs.value(0)
        self.dc.value(1)
        self.spi.write(self.buffer)
        self.cs.value(1)

    def fill(self, color):
        """Fill entire screen with a color."""
        self.fb.fill(color)

    def pixel(self, x, y, color):
        self.fb.pixel(x, y, color)

    def text(self, string, x, y, color, bg=None):
        """Draw text. If bg is set, draw background rectangle first."""
        if bg is not None:
            # 8 pixels per char width, 8 pixels height
            w = len(string) * 8
            self.fb.fill_rect(x, y, w, 8, bg)
        self.fb.text(string, x, y, color)

    def hline(self, x, y, w, color):
        self.fb.hline(x, y, w, color)

    def vline(self, x, y, h, color):
        self.fb.vline(x, y, h, color)

    def rect(self, x, y, w, h, color):
        self.fb.rect(x, y, w, h, color)

    def fill_rect(self, x, y, w, h, color):
        self.fb.fill_rect(x, y, w, h, color)

    def line(self, x0, y0, x1, y1, color):
        self.fb.line(x0, y0, x1, y1, color)

    @staticmethod
    def rgb(r, g, b):
        """Convert 8-bit RGB to RGB565 (byte-swapped for ST7735)."""
        color = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
        # Swap bytes for ST7735 SPI byte order
        return ((color & 0xFF) << 8) | ((color >> 8) & 0xFF)
