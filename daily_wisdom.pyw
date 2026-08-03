"""
Daily Wisdom — shows a Zen koan or Marcus Aurelius quote in a small,
frosted-glass popup at Windows startup: the card background is truly
translucent (you can see your desktop/wallpaper through it) while the
text stays crisp and fully readable.

Save with the .pyw extension (already done) so it runs with pythonw.exe
and never shows a console window.

WINDOWS ONLY. Requires Pillow:
    pip install pillow

Everything else (tkinter, ctypes) is Python standard library.
"""

import ctypes
import os
import random
from ctypes import wintypes

import tkinter as tk
from PIL import Image, ImageDraw, ImageFont

# ----------------------------------------------------------------------
# Content
# ----------------------------------------------------------------------

KOANS = [
    "A monk asked Joshu, \"Does a dog have Buddha-nature?\" Joshu said, \"Mu.\"",
    "Two monks were arguing about a flag. One said the flag was moving, "
    "the other that the wind was moving. The sixth patriarch said: it is "
    "your mind that moves.",
    "What is the sound of one hand clapping?",
    "A student asked, \"What is Buddha?\" The master replied, "
    "\"The cypress tree in the garden.\"",
    "Before enlightenment, chop wood, carry water. After enlightenment, "
    "chop wood, carry water.",
    "A monk asked, \"What is the way?\" The master said, \"Your everyday mind, "
    "that is the way.\"",
    "If you meet the Buddha on the road, kill him.",
    "A cup that is full cannot receive more tea. Empty your cup.",
    "Nan-in served tea to a professor who came to ask about Zen, and kept "
    "pouring after the cup was full. \"It is overfull, no more will go in!\" "
    "\"Like this cup,\" Nan-in said, \"you are full of your own opinions. "
    "How can I show you Zen unless you first empty your cup?\"",
    "A student asked the master, \"What happens after death?\" The master "
    "said, \"I don't know.\" \"But you are a Zen master!\" \"Yes, but not a "
    "dead one.\"",
    "The wild geese do not intend to cast their reflection; the water has "
    "no mind to receive their image.",
    "When you sit, just sit. When you walk, just walk. Above all, don't wobble.",
    "A student asked, \"Does a stone have Buddha-nature?\" The master threw "
    "the stone at him.",
    "The finger pointing at the moon is not the moon.",
    "Not knowing is most intimate.",
]

MARCUS_AURELIUS = [
    "You have power over your mind, not outside events. Realize this, and "
    "you will find strength.",
    "The happiness of your life depends upon the quality of your thoughts.",
    "Waste no more time arguing about what a good man should be. Be one.",
    "It is not death that a man should fear, but he should fear never "
    "beginning to live.",
    "When you arise in the morning, think of what a precious privilege it "
    "is to be alive.",
    "The impediment to action advances action. What stands in the way "
    "becomes the way.",
    "Confine yourself to the present.",
    "If it is not right, do not do it. If it is not true, do not say it.",
    "Very little is needed to make a happy life; it is all within yourself, "
    "in your way of thinking.",
    "How much trouble he avoids who does not look to see what his neighbor "
    "says or does.",
    "Accept the things to which fate binds you, and love the people with "
    "whom fate brings you together.",
    "Everything we hear is an opinion, not a fact. Everything we see is a "
    "perspective, not the truth.",
    "The best revenge is not to be like that.",
    "Loss is nothing else but change, and change is Nature's delight.",
    "Dwell on the beauty of life. Watch the stars, and see yourself running "
    "with them.",
]

# ----------------------------------------------------------------------
# Configuration — tweak these to taste
# ----------------------------------------------------------------------

DISPLAY_SECONDS = 14         # how long the quote stays fully visible
FADE_STEPS = 20               # number of steps used for fade in / fade out
FADE_MS = 25                  # ms between fade steps
MAX_ALPHA = 1.0               # overall opacity ceiling, 0..1 (on top of the
                               # card's own translucency below)
CARD_ALPHA = 150              # 0-255: translucency of the card background
                               # itself. Lower = more see-through. ~150 is a
                               # solid "frosted glass" look.
CORNER_RADIUS = 16
WINDOW_WIDTH = 520
BG_COLOR = "#111114"          # card background tint
TEXT_COLOR = "#e8e6df"
ACCENT_COLOR = "#8a8577"
SCALE = 2                     # supersampling factor for smooth text/corners

PADDING_X = 32
PADDING_TOP = 26
PADDING_BOTTOM = 22
LINE_SPACING = 8
SOURCE_TOP_MARGIN = 14

# ----------------------------------------------------------------------
# Pick today's wisdom
# ----------------------------------------------------------------------

if random.random() < 0.5:
    quote_text = random.choice(KOANS)
    source_text = "— Zen koan"
else:
    quote_text = random.choice(MARCUS_AURELIUS)
    source_text = "— Marcus Aurelius, Meditations"


def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))


BG_RGB = hex_to_rgb(BG_COLOR)
TEXT_RGB = hex_to_rgb(TEXT_COLOR)
ACCENT_RGB = hex_to_rgb(ACCENT_COLOR)

# ----------------------------------------------------------------------
# Fonts
# ----------------------------------------------------------------------


def load_font(filename, size):
    fonts_dir = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    path = os.path.join(fonts_dir, filename)
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        try:
            return ImageFont.truetype("arial.ttf", size)
        except Exception:
            return ImageFont.load_default()


quote_font = load_font("georgiai.ttf", 15 * SCALE)   # italic
source_font = load_font("georgia.ttf", 10 * SCALE)

# ----------------------------------------------------------------------
# Word-wrap and lay out the card at SCALE x resolution, then downsample
# for smooth (anti-aliased) text and rounded corners.
# ----------------------------------------------------------------------

_measure_img = Image.new("RGBA", (10, 10))
_measure_draw = ImageDraw.Draw(_measure_img)


def wrap_text(text, font, max_width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = (current + " " + word).strip()
        if _measure_draw.textlength(candidate, font=font) <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


max_text_width = (WINDOW_WIDTH - 2 * PADDING_X) * SCALE
quote_lines = wrap_text(quote_text, quote_font, max_text_width)

q_bbox = _measure_draw.textbbox((0, 0), "Ag", font=quote_font)
quote_line_h = (q_bbox[3] - q_bbox[1]) + LINE_SPACING * SCALE
quote_block_h = quote_line_h * len(quote_lines)

s_bbox = _measure_draw.textbbox((0, 0), source_text, font=source_font)
source_w = s_bbox[2] - s_bbox[0]
source_h = s_bbox[3] - s_bbox[1]

img_width = WINDOW_WIDTH * SCALE
img_height = (
    PADDING_TOP * SCALE
    + quote_block_h
    + SOURCE_TOP_MARGIN * SCALE
    + source_h
    + PADDING_BOTTOM * SCALE
)

# ----------------------------------------------------------------------
# Render the card
# ----------------------------------------------------------------------

card = Image.new("RGBA", (img_width, img_height), (0, 0, 0, 0))
draw = ImageDraw.Draw(card)

draw.rounded_rectangle(
    [(0, 0), (img_width - 1, img_height - 1)],
    radius=CORNER_RADIUS * SCALE,
    fill=(*BG_RGB, CARD_ALPHA),
)

y = PADDING_TOP * SCALE
for line in quote_lines:
    draw.text((PADDING_X * SCALE, y), line, font=quote_font, fill=(*TEXT_RGB, 255))
    y += quote_line_h

y += SOURCE_TOP_MARGIN * SCALE
draw.text(
    (img_width - PADDING_X * SCALE - source_w, y),
    source_text,
    font=source_font,
    fill=(*ACCENT_RGB, 255),
)

# Downsample for smooth anti-aliased edges
final_w = WINDOW_WIDTH
final_h = img_height // SCALE
card = card.resize((final_w, final_h), Image.LANCZOS)

# ----------------------------------------------------------------------
# Convert to premultiplied BGRA, as required by UpdateLayeredWindow's
# AC_SRC_ALPHA blend mode.
# ----------------------------------------------------------------------


def to_premultiplied_bgra(img):
    img = img.convert("RGBA")
    w, h = img.size
    mult = [[(v * a) // 255 for v in range(256)] for a in range(256)]
    src = img.tobytes()
    out = bytearray(len(src))
    for i in range(0, len(src), 4):
        r, g, b, a = src[i], src[i + 1], src[i + 2], src[i + 3]
        m = mult[a]
        out[i] = m[b]
        out[i + 1] = m[g]
        out[i + 2] = m[r]
        out[i + 3] = a
    return bytes(out)


pixel_data = to_premultiplied_bgra(card)

# ----------------------------------------------------------------------
# Win32 plumbing
# ----------------------------------------------------------------------

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_NOACTIVATE = 0x08000000
HWND_BOTTOM = 1
SWP_NOMOVE = 0x0002
SWP_NOSIZE = 0x0001
SWP_NOACTIVATE = 0x0010
ULW_ALPHA = 0x00000002
AC_SRC_OVER = 0x00
AC_SRC_ALPHA = 0x01
DIB_RGB_COLORS = 0
BI_RGB = 0


class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


class SIZEWIN(ctypes.Structure):
    _fields_ = [("cx", ctypes.c_long), ("cy", ctypes.c_long)]


class BLENDFUNCTION(ctypes.Structure):
    _fields_ = [
        ("BlendOp", ctypes.c_ubyte),
        ("BlendFlags", ctypes.c_ubyte),
        ("SourceConstantAlpha", ctypes.c_ubyte),
        ("AlphaFormat", ctypes.c_ubyte),
    ]


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD),
        ("biWidth", ctypes.c_long),
        ("biHeight", ctypes.c_long),
        ("biPlanes", wintypes.WORD),
        ("biBitCount", wintypes.WORD),
        ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD),
        ("biXPelsPerMeter", ctypes.c_long),
        ("biYPelsPerMeter", ctypes.c_long),
        ("biClrUsed", wintypes.DWORD),
        ("biClrImportant", wintypes.DWORD),
    ]


class BITMAPINFO(ctypes.Structure):
    _fields_ = [("bmiHeader", BITMAPINFOHEADER), ("bmiColors", wintypes.DWORD * 3)]


user32.GetParent.argtypes = [wintypes.HWND]
user32.GetParent.restype = wintypes.HWND
user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
user32.GetWindowLongW.restype = ctypes.c_long
user32.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_long]
user32.SetWindowLongW.restype = ctypes.c_long
user32.SetWindowPos.argtypes = [
    wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
    ctypes.c_int, ctypes.c_int, wintypes.UINT,
]
user32.SetWindowPos.restype = wintypes.BOOL
user32.GetDC.argtypes = [wintypes.HWND]
user32.GetDC.restype = wintypes.HDC
user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
user32.ReleaseDC.restype = ctypes.c_int
user32.UpdateLayeredWindow.argtypes = [
    wintypes.HWND, wintypes.HDC, ctypes.POINTER(POINT), ctypes.POINTER(SIZEWIN),
    wintypes.HDC, ctypes.POINTER(POINT), wintypes.COLORREF,
    ctypes.POINTER(BLENDFUNCTION), wintypes.DWORD,
]
user32.UpdateLayeredWindow.restype = wintypes.BOOL

gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]
gdi32.CreateCompatibleDC.restype = wintypes.HDC
gdi32.CreateDIBSection.argtypes = [
    wintypes.HDC, ctypes.POINTER(BITMAPINFO), wintypes.UINT,
    ctypes.POINTER(ctypes.c_void_p), wintypes.HANDLE, wintypes.DWORD,
]
gdi32.CreateDIBSection.restype = wintypes.HBITMAP
gdi32.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
gdi32.SelectObject.restype = wintypes.HGDIOBJ
gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
gdi32.DeleteObject.restype = wintypes.BOOL
gdi32.DeleteDC.argtypes = [wintypes.HDC]
gdi32.DeleteDC.restype = wintypes.BOOL

# ----------------------------------------------------------------------
# Build the (invisible-until-ready) host window
# ----------------------------------------------------------------------

root = tk.Tk()
root.withdraw()
root.overrideredirect(True)

screen_w = root.winfo_screenwidth()
screen_h = root.winfo_screenheight()
pos_x = (screen_w - final_w) // 2
pos_y = int(screen_h * 0.22)
root.geometry(f"{final_w}x{final_h}+{pos_x}+{pos_y}")
root.update_idletasks()

hwnd = user32.GetParent(root.winfo_id())
if not hwnd:
    hwnd = root.winfo_id()

style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style | WS_EX_LAYERED | WS_EX_NOACTIVATE)


def send_to_back():
    user32.SetWindowPos(
        hwnd, HWND_BOTTOM, 0, 0, 0, 0,
        SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE,
    )


# Build the DIB section holding our rendered, premultiplied pixels
hdc_screen = user32.GetDC(0)
hdc_mem = gdi32.CreateCompatibleDC(hdc_screen)

bmi = BITMAPINFO()
bmi.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
bmi.bmiHeader.biWidth = final_w
bmi.bmiHeader.biHeight = -final_h  # negative = top-down
bmi.bmiHeader.biPlanes = 1
bmi.bmiHeader.biBitCount = 32
bmi.bmiHeader.biCompression = BI_RGB

bits_ptr = ctypes.c_void_p()
hbitmap = gdi32.CreateDIBSection(
    hdc_screen, ctypes.byref(bmi), DIB_RGB_COLORS, ctypes.byref(bits_ptr), None, 0
)
ctypes.memmove(bits_ptr, pixel_data, len(pixel_data))
old_bitmap = gdi32.SelectObject(hdc_mem, hbitmap)


def render_frame(alpha_byte):
    blend = BLENDFUNCTION(AC_SRC_OVER, 0, max(0, min(255, alpha_byte)), AC_SRC_ALPHA)
    pt_src = POINT(0, 0)
    pt_dst = POINT(pos_x, pos_y)
    sz = SIZEWIN(final_w, final_h)
    user32.UpdateLayeredWindow(
        hwnd, hdc_screen, ctypes.byref(pt_dst), ctypes.byref(sz),
        hdc_mem, ctypes.byref(pt_src), 0, ctypes.byref(blend), ULW_ALPHA,
    )


def cleanup():
    gdi32.SelectObject(hdc_mem, old_bitmap)
    gdi32.DeleteObject(hbitmap)
    gdi32.DeleteDC(hdc_mem)
    user32.ReleaseDC(0, hdc_screen)


# Show the (still fully transparent) window, then fade it in
render_frame(0)
root.deiconify()
send_to_back()

# Click anywhere on the popup to dismiss it immediately
def dismiss(event=None):
    fade_out()


root.bind("<Button-1>", dismiss)

# ----------------------------------------------------------------------
# Fade animation + auto-close
# ----------------------------------------------------------------------


def fade_in(step=0):
    alpha_byte = int(255 * MAX_ALPHA * (step / FADE_STEPS))
    render_frame(alpha_byte)
    send_to_back()
    if step < FADE_STEPS:
        root.after(FADE_MS, fade_in, step + 1)
    else:
        root.after(DISPLAY_SECONDS * 1000, fade_out)


def fade_out(step=0):
    alpha_byte = int(255 * MAX_ALPHA * (1 - step / FADE_STEPS))
    render_frame(alpha_byte)
    if step < FADE_STEPS:
        root.after(FADE_MS, fade_out, step + 1)
    else:
        cleanup()
        root.destroy()


root.after(200, fade_in)  # brief pause before fading in
root.mainloop()
