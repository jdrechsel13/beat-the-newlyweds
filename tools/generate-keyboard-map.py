#!/usr/bin/env python3
"""Generate a clean US/International QWERTY keyboard shortcut map for OBS Studio (docs/media/obs-shortcuts-qwerty.png)."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "media" / "obs-shortcuts-qwerty.png"

BG = (15, 23, 42)
BOARD_BG = (24, 32, 50)
KEY_IDLE = (40, 50, 72)
KEY_BORDER = (71, 85, 105)
TEXT_LIGHT = (248, 250, 252)
TEXT_MUTED = (148, 163, 184)

COL_PUB = (210, 38, 48)
COL_BP = (37, 99, 235)
COL_UTIL = (16, 150, 104)
COL_SFX = (217, 138, 12)
COL_MUSIC = (139, 75, 224)
COL_SCENE = (13, 148, 136)
COL_MOD = (71, 85, 105)


def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    for cand in [
        Path(r"C:\Windows\Fonts") / name,
        Path(r"C:\Windows\Fonts\segoeuib.ttf"),
        Path(r"C:\Windows\Fonts\arialbd.ttf"),
    ]:
        if cand.exists():
            return ImageFont.truetype(str(cand), size=size)
    return ImageFont.load_default()


ACTIVE_KEYS: dict[str, tuple[tuple[int, int, int], str, str]] = {
    "F1": (COL_SCENE, "PPT", "Full"),
    "F2": (COL_SCENE, "Quiz", "Default"),
    "F3": (COL_SCENE, "4 Rnds", "Grid"),
    "F4": (COL_SCENE, "Board", "Overall"),
    "F5": (COL_SCENE, "Mini", "Compact"),
    "F6": (COL_SCENE, "Black", "Blank"),
    "A": (COL_PUB, "Game", "Aud. +1"),
    "S": (COL_BP, "Game", "Pair +1"),
    "D": (COL_PUB, "Total", "Aud. +1"),
    "F": (COL_BP, "Total", "Pair +1"),
    "Z": (COL_PUB, "4-Rnd", "Aud. +1"),
    "X": (COL_BP, "4-Rnd", "Pair +1"),
    "C": (COL_UTIL, "Round", "Next"),
    "R": (COL_UTIL, "Reset", "Game 0"),
    "U": (COL_SFX, "Correct", "SFX"),
    "I": (COL_SFX, "Wrong", "Buzzer"),
    "O": (COL_SFX, "3-2-1", "3s Horn"),
    "P": (COL_SFX, "5 Sec", "5s Horn"),
    "J": (COL_MUSIC, "Action", "On/Off"),
    "K": (COL_MUSIC, "Focus", "On/Off"),
    "L": (COL_MUSIC, "Show", "On/Off"),
    "Ctrl": (COL_MOD, "Always", "hold"),
    "Alt": (COL_MOD, "Always", "hold"),
    "Shift": (COL_MOD, "+ Shift", "= Minus"),
}


def main() -> None:
    W, H = 1600, 820
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    f_title = _font("segoeuib.ttf", 36)
    f_sub = _font("segoeui.ttf", 21)
    f_key = _font("segoeuib.ttf", 22)
    f_key_sm = _font("segoeuib.ttf", 17)
    f_lbl = _font("segoeuib.ttf", 14)
    f_lbl2 = _font("segoeui.ttf", 13)
    f_leg = _font("segoeuib.ttf", 17)

    d.text((52, 30), "OBS Live Shortcuts (US / International QWERTY Keyboard)", font=f_title, fill=TEXT_LIGHT)
    d.text(
        (52, 78),
        "All shortcuts use Ctrl + Alt + Key (never conflicts with PowerPoint) · + Shift = Minus / Back / Full Reset",
        font=f_sub,
        fill=(253, 224, 71),
    )

    bx0, by0, bx1, by1 = 44, 126, W - 44, 666
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=24, fill=BOARD_BG, outline=(51, 65, 85), width=3)

    u = 94
    gap = 8
    kh = 82

    def draw_key(x: float, y: float, w: float, h: float, cap: str) -> None:
        info = ACTIVE_KEYS.get(cap)
        if info:
            col, t1, t2 = info
            fill = col
            border = (255, 255, 255) if col != COL_MOD else (148, 163, 184)
            bw = 2
        else:
            fill = KEY_IDLE
            border = KEY_BORDER
            bw = 1
            t1, t2 = "", ""

        d.rounded_rectangle((x, y, x + w, y + h), radius=12, fill=fill, outline=border, width=bw)

        if info:
            kf = f_key if len(cap) <= 2 else f_key_sm
            d.text((x + 10, y + 7), cap, font=kf, fill=(255, 255, 255))
            b1 = d.textbbox((0, 0), t1, font=f_lbl)
            d.text((x + (w - (b1[2] - b1[0])) / 2, y + h - 38), t1, font=f_lbl, fill=(255, 255, 255))
            b2 = d.textbbox((0, 0), t2, font=f_lbl2)
            d.text((x + (w - (b2[2] - b2[0])) / 2, y + h - 20), t2, font=f_lbl2, fill=(241, 245, 249))
        else:
            kf = f_key_sm if len(cap) > 1 else f_key
            b = d.textbbox((0, 0), cap, font=kf)
            d.text((x + (w - (b[2] - b[0])) / 2, y + (h - (b[3] - b[1])) / 2 - 2), cap, font=kf, fill=TEXT_MUTED)

    start_x = bx0 + 26
    y = by0 + 24

    f_row = [
        ("Esc", 1.0), (None, 0.55),
        ("F1", 1.0), ("F2", 1.0), ("F3", 1.0), ("F4", 1.0), (None, 0.35),
        ("F5", 1.0), ("F6", 1.0), ("F7", 1.0), ("F8", 1.0), (None, 0.35),
        ("F9", 1.0), ("F10", 1.0), ("F11", 1.0), ("F12", 1.0),
    ]
    cx = start_x
    for cap, mult in f_row:
        if cap is not None:
            draw_key(cx, y, mult * u - gap, 70, cap)
        cx += mult * u

    y += 88
    num_row = [
        ("`", 1.0), ("1", 1.0), ("2", 1.0), ("3", 1.0), ("4", 1.0), ("5", 1.0),
        ("6", 1.0), ("7", 1.0), ("8", 1.0), ("9", 1.0), ("0", 1.0), ("-", 1.0), ("=", 1.0), ("Back", 2.0),
    ]
    cx = start_x
    for cap, mult in num_row:
        draw_key(cx, y, mult * u - gap, 60, cap)
        cx += mult * u

    y += 72
    q_row = [
        ("Tab", 1.5), ("Q", 1.0), ("W", 1.0), ("E", 1.0), ("R", 1.0), ("T", 1.0),
        ("Y", 1.0), ("U", 1.0), ("I", 1.0), ("O", 1.0), ("P", 1.0), ("[", 1.0), ("]", 1.0), ("\\", 1.5),
    ]
    cx = start_x
    for cap, mult in q_row:
        draw_key(cx, y, mult * u - gap, kh, cap)
        cx += mult * u

    y += kh + 10
    a_row = [
        ("Caps", 1.75), ("A", 1.0), ("S", 1.0), ("D", 1.0), ("F", 1.0), ("G", 1.0),
        ("H", 1.0), ("J", 1.0), ("K", 1.0), ("L", 1.0), (";", 1.0), ("'", 1.0), ("Enter", 2.25),
    ]
    cx = start_x
    for cap, mult in a_row:
        draw_key(cx, y, mult * u - gap, kh, cap)
        cx += mult * u

    y += kh + 10
    z_row = [
        ("Shift", 2.25), ("Z", 1.0), ("X", 1.0), ("C", 1.0), ("V", 1.0),
        ("B", 1.0), ("N", 1.0), ("M", 1.0), (",", 1.0), (".", 1.0), ("/", 1.0), ("Shift", 2.75),
    ]
    cx = start_x
    for cap, mult in z_row:
        draw_key(cx, y, mult * u - gap, kh, cap)
        cx += mult * u

    y += kh + 10
    b_row = [
        ("Ctrl", 1.5), ("Win", 1.25), ("Alt", 1.35), ("Space (Advance PowerPoint Slide)", 6.2),
        ("Alt", 1.35), ("Fn", 1.25), ("Ctrl", 2.1),
    ]
    cx = start_x
    for cap, mult in b_row:
        draw_key(cx, y, mult * u - gap, 68, cap)
        cx += mult * u

    legend_items = [
        (COL_PUB, "Team Audience (left: A, D, Z)"),
        (COL_BP, "Team Newlyweds (right: S, F, X)"),
        (COL_UTIL, "Round & Reset (C, R · +Shift = back / Reset All)"),
        (COL_SFX, "Sound Effects (U, I, O, P)"),
        (COL_MUSIC, "Music Toggle (J, K, L)"),
        (COL_SCENE, "OBS Scenes (F1–F6)"),
    ]
    ly1, ly2 = 696, 748
    lx_cols = [52, 540, 1040]
    for idx, (col, text) in enumerate(legend_items):
        lx = lx_cols[idx % 3]
        ly = ly1 if idx // 3 == 0 else ly2
        d.rounded_rectangle((lx, ly + 2, lx + 26, ly + 28), radius=6, fill=col, outline=(255, 255, 255), width=2)
        d.text((lx + 38, ly + 3), text, font=f_leg, fill=TEXT_LIGHT)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, optimize=True)
    print(f"Generated {OUT.relative_to(ROOT)} ({W}x{H})")


if __name__ == "__main__":
    main()
