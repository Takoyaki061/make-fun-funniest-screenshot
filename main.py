#!/usr/bin/env python3
"""Funniest Screenshot On Your Phone — make.fun entry.

Renders a phone screenshot (a WhatsApp-style chat: the wrong-chat-to-the-
boss disaster) as a PNG and writes it to /output/entry.png.

Pure Python 3.13 stdlib only: the grader image has no PIL, so this file
ships its own PNG encoder (zlib) and its own 5x7 bitmap font. Output is
fully deterministic (fixed time, no randomness, no network, no clock).

Gate: PNG, at most 1 MiB, at most 1024x1024 pixels. Canvas is 768x1024.
"""

import os
import struct
import zlib

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font. Each glyph is 7 rows of 5 characters ('#' = ink).
FONT = {
    'A': (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    'B': ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    'C': (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    'D': ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    'E': ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    'F': ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    'G': (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    'H': ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    'I': ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"),
    'J': ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    'K': ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    'L': ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    'M': ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    'N': ("#   #", "##  #", "# # #", "#  ##", "#   #", "#   #", "#   #"),
    'O': (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    'P': ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    'Q': (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    'R': ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    'S': (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    'T': ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    'U': ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    'V': ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    'W': ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    'X': ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    'Y': ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    'Z': ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    'a': ("     ", "     ", " ####", "    #", " ####", "#   #", " ### "),
    'b': ("#    ", "#    ", "#### ", "#   #", "#   #", "#   #", "#### "),
    'c': ("     ", "     ", " ####", "#    ", "#    ", "#    ", " ####"),
    'd': ("    #", "    #", " ####", "#   #", "#   #", "#   #", " ####"),
    'e': ("     ", "     ", " ### ", "#   #", "#####", "#    ", " ### "),
    'f': ("  ## ", " #  #", " #   ", "#### ", " #   ", " #   ", " #   "),
    'g': ("     ", "     ", " ####", "#   #", "#   #", " ### ", " #   "),
    'h': ("#    ", "#    ", "#### ", "#   #", "#   #", "#   #", "#   #"),
    'i': ("  #  ", "     ", " ##  ", "  #  ", "  #  ", "  #  ", " ### "),
    'j': ("   # ", "     ", "  ## ", "   # ", "   # ", "   # ", "   # "),
    'k': ("#    ", "#    ", "#  # ", "# #  ", "##   ", "# #  ", "#  # "),
    'l': (" ##  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    'm': ("     ", "     ", "## # ", "# # #", "# # #", "# # #", "# # #"),
    'n': ("     ", "     ", "#### ", "#   #", "#   #", "#   #", "#   #"),
    'o': ("     ", "     ", " ### ", "#   #", "#   #", "#   #", " ### "),
    'p': ("     ", "     ", "#### ", "#   #", "#   #", "#### ", "#    "),
    'q': ("     ", "     ", " ####", "#   #", "#   #", " ####", "    #"),
    'r': ("     ", "     ", "# ## ", "##  #", "#    ", "#    ", "#    "),
    's': ("     ", "     ", " ####", "#    ", " ### ", "    #", "#### "),
    't': (" #   ", " #   ", "#### ", " #   ", " #   ", " #   ", "  ## "),
    'u': ("     ", "     ", "#   #", "#   #", "#   #", "#  ##", " ## #"),
    'v': ("     ", "     ", "#   #", "#   #", "#   #", " # # ", "  #  "),
    'w': ("     ", "     ", "#   #", "# # #", "# # #", "# # #", " # # "),
    'x': ("     ", "     ", "#   #", " # # ", "  #  ", " # # ", "#   #"),
    'y': ("     ", "     ", "#   #", "#   #", "#   #", " ####", "    #"),
    'z': ("     ", "     ", "#####", "   # ", "  #  ", " #   ", "#####"),
    '0': (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    '1': ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    '2': (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    '3': ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    '4': ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    '5': ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    '6': (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    '7': ("#####", "    #", "   # ", "   # ", "  #  ", "  #  ", "  #  "),
    '8': (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    '9': (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    ' ': ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    '.': ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    ',': ("     ", "     ", "     ", "     ", " ##  ", " ##  ", " #   "),
    '!': ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    '?': (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    "'": ("  #  ", "  #  ", " #   ", "     ", "     ", "     ", "     "),
    ':': ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    ';': ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", " #   "),
    '(': ("   # ", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   # "),
    ')': (" #   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", " #   "),
    '-': ("     ", "     ", "     ", " ### ", "     ", "     ", "     "),
    '/': ("    #", "    #", "   # ", "  #  ", " #   ", "#    ", "#    "),
    '+': ("     ", "  #  ", "  #  ", " ### ", "  #  ", "  #  ", "     "),
    '&': (" ### ", "#   #", "# #  ", " #   ", "# # #", "#  # ", " ## #"),
    '%': ("##  #", "## # ", "   # ", "  #  ", " #   ", "# ## ", "#  ##"),
    '@': (" ### ", "#   #", "# ###", "# # #", "# ###", "#    ", " ### "),
    '"': (" # # ", " # # ", "     ", "     ", "     ", "     ", "     "),
    '$': ("  #  ", " ####", "# #  ", " ### ", "  # #", "#### ", "  #  "),
    '#': (" # # ", " # # ", "#####", " # # ", "#####", " # # ", " # # "),
    '*': ("     ", " # # ", " ### ", "#####", " ### ", " # # ", "     "),
    '=': ("     ", "     ", " ### ", "     ", " ### ", "     ", "     "),
    '_': ("     ", "     ", "     ", "     ", "     ", "     ", " ### "),
    # Custom heart glyph (drawn red after "babe").
    '\u2665': ("## ##", "#####", "#####", " ### ", "  #  ", "     ", "     "),
}

CHAR_W, CHAR_H = 5, 7


def text_width(text, scale):
    """Pixel width of text at the given font scale (1px tracking)."""
    return len(text) * (CHAR_W + 1) * scale - scale if text else 0


def draw_text(c, x, y, text, scale, color, special=None):
    """Draw text with its top-left at (x, y). Returns the pixel width.

    special: optional {char: color} override, e.g. a red heart glyph.
    """
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT['?'])
        col = (special or {}).get(ch, color)
        for row in range(CHAR_H):
            bits = glyph[row]
            for col_i in range(CHAR_W):
                if bits[col_i] == '#':
                    c.fill_rect(cx + col_i * scale, y + row * scale,
                                scale, scale, col)
        cx += (CHAR_W + 1) * scale
    return cx - x - scale if text else 0


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines fitting max_width."""
    words, lines, cur = text.split(' '), [], ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------- canvas -----
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def _idx(self, x, y):
        return (y * self.w + x) * 3

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self._idx(x, y)
            self.px[i:i + 3] = color

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, self.w), min(y + h, self.h)
        for yy in range(y0, y1):
            i = self._idx(x0, yy)
            self.px[i:i + (x1 - x0) * 3] = color * (x1 - x0)

    def fill_circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else -1
            if dx >= 0:
                self.fill_rect(cx - dx, yy, dx * 2 + 1, 1, color)

    def fill_round_rect(self, x, y, w, h, r, color):
        self.fill_rect(x + r, y, w - 2 * r, h, color)
        self.fill_rect(x, y + r, w, h - 2 * r, color)
        for cx, cy in ((x + r, y + r), (x + w - r - 1, y + r),
                       (x + r, y + h - r - 1), (x + w - r - 1, y + h - r - 1)):
            self.fill_circle(cx, cy, r, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err, x, y = dx + dy, x0, y0
        while True:
            self.fill_rect(x, y, thick, thick, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def to_png(self):
        def chunk(kind, data):
            out = struct.pack('>I', len(data)) + kind + data
            return out + struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)
        raw = b''.join(b'\x00' + bytes(self.px[y * self.w * 3:(y + 1) * self.w * 3])
                       for y in range(self.h))
        ihdr = struct.pack('>IIBBBBB', self.w, self.h, 8, 2, 0, 0, 0)
        return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
                + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


# ------------------------------------------------------------ palette -----
WHITE = bytes((255, 255, 255))
INK = bytes((17, 27, 33))          # chat text
GREY = bytes((102, 119, 129))      # timestamps
HEADER = bytes((0, 128, 105))      # WhatsApp header green
HEADER_SUB = bytes((205, 231, 224))
CHAT_BG = bytes((239, 234, 226))   # chat background
OUT_BUBBLE = bytes((217, 253, 211))
IN_BUBBLE = bytes((255, 255, 255))
TICK_BLUE = bytes((83, 189, 235))
CHIP_BG = bytes((213, 225, 229))
INPUT_BG = bytes((255, 255, 255))
PLACEHOLDER = bytes((134, 150, 160))
AVATAR = bytes((0, 168, 132))
HEART = bytes((230, 60, 60))
BATTERY_LOW = bytes((255, 190, 60))

W, H = 768, 1024
SCALE = 3          # chat text scale
SMALL = 2          # timestamp scale


def draw_tick(c, x, y, color, s=2):
    """WhatsApp double-tick (two check marks) at (x, y)."""
    for ox in (0, 9):
        c.line(x + ox, y + 5 * s, x + ox + 3 * s, y + 8 * s, color, s)
        c.line(x + ox + 3 * s, y + 8 * s, x + ox + 8 * s, y, color, s)


def bubble(c, x, y, lines, outgoing, time_str):
    """Draw one chat bubble; returns its height."""
    pad_x, pad_y, gap = 18, 12, 8
    line_h = (CHAR_H + 2) * SCALE
    text_w = max(text_width(t, SCALE) for t in lines)
    meta_w = text_width(time_str, SMALL) + (26 if outgoing else 4)
    bw = max(text_w, 0) + pad_x * 2
    # Time + ticks sit on the last line, so widen the bubble if needed.
    last_w = text_width(lines[-1], SCALE)
    if last_w + gap + meta_w > text_w + pad_x:
        bw = last_w + gap + meta_w + pad_x * 2
    bh = pad_y * 2 + line_h * len(lines)
    color = OUT_BUBBLE if outgoing else IN_BUBBLE
    c.fill_round_rect(x, y, bw, bh, 14, color)
    ty = y + pad_y
    for line in lines:
        draw_text(c, x + pad_x, ty, line, SCALE, INK,
                  special={'\u2665': HEART})
        ty += line_h
    # Timestamp (and blue double-tick) at the bottom right of last line.
    mx = x + bw - pad_x - text_width(time_str, SMALL)
    my = y + bh - pad_y - CHAR_H * SMALL
    draw_text(c, mx, my, time_str, SMALL, GREY)
    if outgoing:
        draw_tick(c, mx - 24, my - 2, TICK_BLUE)
    return bh


def render():
    c = Canvas(W, H, CHAT_BG)

    # ---- status bar + app header (one green block) ----
    c.fill_rect(0, 0, W, 128, HEADER)
    draw_text(c, 28, 14, "21:47", 3, WHITE)
    # signal bars
    for i, bh in enumerate((6, 10, 14, 18)):
        c.fill_rect(636 + i * 9, 30 - bh, 6, bh, WHITE)
    # wifi: three arcs as stacked bars
    for i, bw in enumerate((20, 14, 8)):
        c.fill_rect(686 + (20 - bw) // 2, 16 + i * 6, bw, 3, WHITE)
    # battery: outline + 12% fill + nub
    c.fill_rect(716, 12, 34, 18, WHITE)
    c.fill_rect(718, 14, 30, 14, HEADER)
    c.fill_rect(718, 14, 4, 14, BATTERY_LOW)
    c.fill_rect(750, 17, 3, 8, WHITE)

    # ---- header row ----
    # back arrow (points left)
    c.line(46, 76, 28, 92, WHITE, 4)
    c.line(46, 108, 28, 92, WHITE, 4)
    # avatar circle with initials
    c.fill_circle(86, 92, 26, AVATAR)
    draw_text(c, 72, 82, "MH", 3, WHITE)
    # contact name + online status
    draw_text(c, 126, 72, "Mr. Hartono (Boss)", 3, WHITE)
    draw_text(c, 126, 100, "online", 2, HEADER_SUB)
    # video icon: white rounded rect with a white lens triangle
    c.fill_round_rect(632, 80, 32, 24, 4, WHITE)
    c.line(664, 85, 678, 92, WHITE, 4)
    c.line(678, 92, 664, 99, WHITE, 4)
    c.line(664, 85, 664, 99, WHITE, 4)
    # call icon: white ring
    c.fill_circle(720, 92, 13, WHITE)
    c.fill_circle(720, 92, 9, HEADER)
    c.fill_circle(720, 92, 4, WHITE)

    # ---- date chip ----
    chip = "Today"
    cw = text_width(chip, SMALL) + 36
    cx = (W - cw) // 2
    c.fill_round_rect(cx, 148, cw, 34, 17, CHIP_BG)
    draw_text(c, cx + 18, 156, chip, SMALL, GREY)

    # ---- chat bubbles ----
    y = 206
    convo = [
        ("love you, goodnight babe \u2665", True, "21:47"),
        ("WAIT wrong chat!!", True, "21:47"),
        ("that was for my girlfriend", True, "21:47"),
        ("Noted.", False, "21:48"),
        ("See you at 9. Bring coffee.", False, "21:48"),
        ("yes sir.", True, "21:48"),
        ("And tell your girlfriend I said hi.", False, "21:49"),
    ]
    max_w = 560
    for text, out, t in convo:
        lines = wrap_text(text, SCALE, max_w - 36)
        # measure bubble width the same way bubble() does
        text_w = max(text_width(tl, SCALE) for tl in lines)
        last_w = text_width(lines[-1], SCALE)
        meta_w = text_width(t, SMALL) + (26 if out else 4)
        bw = text_w + 36
        if last_w + 8 + meta_w > text_w + 18:
            bw = last_w + 8 + meta_w + 36
        x = (W - 24 - bw) if out else 24
        bh = bubble(c, x, y, lines, out, t)
        y += bh + 24

    # ---- message input bar ----
    c.fill_rect(0, H - 96, W, 96, CHAT_BG)
    c.fill_round_rect(16, H - 82, W - 96, 56, 28, INPUT_BG)
    draw_text(c, 36, H - 64, "Message", 3, PLACEHOLDER)
    # attach "+" at the right end of the field
    px = W - 96 - 44
    c.fill_rect(px - 3, H - 66, 6, 24, PLACEHOLDER)
    c.fill_rect(px - 12, H - 57, 24, 6, PLACEHOLDER)
    c.fill_circle(W - 48, H - 54, 24, HEADER)
    c.fill_round_rect(W - 56, H - 66, 16, 22, 8, WHITE)
    c.fill_rect(W - 52, H - 44, 8, 6, WHITE)
    # home indicator
    c.fill_round_rect(W // 2 - 70, H - 14, 140, 6, 3, bytes((120, 120, 120)))
    return c


def main():
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    png = render().to_png()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print(f"wrote {path}: {len(png)} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
