"""
XERO UI Kit.
Includes Dark (default) & Light mode support.
Special comments marked with # === CUSTOMIZE HERE === allow easy editing.
"""

from __future__ import annotations

import math
import platform
import threading
import time
from pathlib import Path

from PyQt6.QtCore import (
    QBuffer, QByteArray, QIODevice, QLineF, QPointF, QRectF, Qt, QTimer,
    pyqtSignal,
)
from PyQt6.QtGui import (
    QBrush, QColor, QConicalGradient, QDragEnterEvent, QDropEvent, QFont,
    QIntValidator, QPainter, QPen, QPixmap, QRadialGradient, QShortcut,
    QKeySequence, QTextCursor,
)
from PyQt6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QFileDialog, QFrame, QGridLayout,
    QHBoxLayout, QLabel, QLineEdit, QPushButton, QScrollArea, QSizePolicy,
    QStackedWidget, QTextEdit, QVBoxLayout, QWidget,
)

_OS = platform.system()


# ═════════════════════════════════════════════════════════════════════════════
# === CUSTOMIZE HERE: MAIN COLOR PALETTE (Dark + Light modes) ===    
# ═════════════════════════════════════════════════════════════════════════════

class C:
    BG        = "#00060a"
    PANEL     = "#010d14"
    PANEL2    = "#010f18"
    BORDER    = "#0d3347"
    BORDER_B  = "#1a5c7a"
    BORDER_A  = "#0f4060"
    PRI       = "#00d4ff"
    PRI_DIM   = "#007a99"
    PRI_GHO   = "#001f2e"
    ACC       = "#ff6b00"
    ACC2      = "#ffcc00"
    GREEN     = "#00ff88"
    GREEN_D   = "#00aa55"
    RED       = "#ff3355"
    MUTED_C   = "#ff3366"
    TEXT      = "#8ffcff"
    TEXT_DIM  = "#3a8a9a"
    TEXT_MED  = "#5ab8cc"
    WHITE     = "#d8f8ff"
    DARK      = "#000d14"
    BAR_BG    = "#011520"


_HUE_LINKED = (
    "BG", "PANEL", "PANEL2", "BORDER", "BORDER_B", "BORDER_A",
    "PRI", "PRI_DIM", "PRI_GHO", "TEXT", "TEXT_DIM", "TEXT_MED",
    "WHITE", "DARK", "BAR_BG",
)
_ALL_KEYS = tuple(
    "BG PANEL PANEL2 BORDER BORDER_B BORDER_A PRI PRI_DIM PRI_GHO "
    "ACC ACC2 GREEN GREEN_D RED MUTED_C TEXT TEXT_DIM TEXT_MED "
    "WHITE DARK BAR_BG".split()
)

_DARK_FULL_DEFAULTS: dict[str, str] = {k: getattr(C, k) for k in _ALL_KEYS}
_PALETTE_DEFAULTS = {k: getattr(C, k) for k in _HUE_LINKED}
DEFAULT_UI_COLOR = _DARK_FULL_DEFAULTS["PRI"]

_LIGHT_FULL_DEFAULTS: dict[str, str] = {
    "BG":       "#eef6f9",
    "PANEL":    "#ffffff",
    "PANEL2":   "#f4fafc",
    "BORDER":   "#b9d6e2",
    "BORDER_B": "#7fb8cc",
    "BORDER_A": "#9cc8d8",
    "PRI":      "#0088aa",
    "PRI_DIM":  "#006680",
    "PRI_GHO":  "#cceef7",
    "ACC":      "#d95b00",
    "ACC2":     "#b38600",
    "GREEN":    "#008f4c",
    "GREEN_D":  "#006b39",
    "RED":      "#cc2244",
    "MUTED_C":  "#cc2244",
    "TEXT":     "#0a3b4a",
    "TEXT_DIM": "#4a7a88",
    "TEXT_MED": "#2a6273",
    "WHITE":    "#061e26",
    "DARK":     "#dbe9f0",
    "BAR_BG":   "#d0e4ec",
}

_current_mode: str = "dark"
_current_accent: str = DEFAULT_UI_COLOR


# ═════════════════════════════════════════════════════════════════════════════
# === CUSTOMIZE HERE: PRESET ACCENT COLOR SWATCHES (Settings → Appearance) ===
# ═════════════════════════════════════════════════════════════════════════════

PRESET_ACCENT_COLORS = [
    ("Cyan",   "#00d4ff"),
    ("Orange", "#ff6b00"),
    ("Green",  "#00ff88"),
    ("Purple", "#b44cff"),
    ("Pink",   "#ff4499"),
    ("Amber",  "#ffcc00"),
    ("Red",    "#ff3355"),
    ("Blue",   "#3388ff"),
]

_EXTRA_DARK_TO_LIGHT = {
    "#000d12": "#ffffff",
    "#001a08": "#dff7ea",
    "#041a0d": "#dcf7e8",
    "#082a15": "#c8f0da",
    "#1a0508": "#fde2e6",
    "#2a080d": "#fbd0d6",
    "#1a0810": "#fde2ec",
    "#2a0c18": "#fbd0e0",
    "rgba(0, 6, 10, 242)": "rgba(240, 247, 250, 245)",
    "rgba(0, 6, 10, 245)": "rgba(240, 247, 250, 248)",
    "rgba(0, 6, 10, 246)": "rgba(240, 247, 250, 248)",
    "rgba(0, 6, 10, 248)": "rgba(240, 247, 250, 248)",
    "rgba(0, 6, 10, 250)": "rgba(240, 247, 250, 248)",
    "rgba(0, 8, 14, 248)": "rgba(240, 247, 250, 248)",
    "rgba(14, 3, 0, 250)": "rgba(252, 240, 238, 250)",
    "rgba(255,107,0,40)":  "rgba(217,91,0,35)",
    "rgba(255,204,0,30)":  "rgba(179,134,0,30)",
}
_EXTRA_LIGHT_TO_DARK = {
    "#ffffff": "#000d12",
    "#dff7ea": "#001a08",
    "#dcf7e8": "#041a0d",
    "#c8f0da": "#082a15",
    "#fde2e6": "#1a0508",
    "#fbd0d6": "#2a080d",
    "#fde2ec": "#1a0810",
    "#fbd0e0": "#2a0c18",
    "rgba(240, 247, 250, 245)": "rgba(0, 6, 10, 242)",
    "rgba(240, 247, 250, 248)": "rgba(0, 6, 10, 248)",
    "rgba(252, 240, 238, 250)": "rgba(14, 3, 0, 250)",
    "rgba(217,91,0,35)":        "rgba(255,107,0,40)",
    "rgba(179,134,0,30)":       "rgba(255,204,0,30)",
}


def _hue_shift_palette(base_full: dict[str, str], accent_hex: str) -> bool:
    import colorsys

    accent_hex = (accent_hex or "").strip().lower()
    if not (accent_hex.startswith("#") and len(accent_hex) == 7):
        return False
    try:
        int(accent_hex[1:], 16)
    except ValueError:
        return False

    def _hsv(h: str):
        r = int(h[1:3], 16) / 255
        g = int(h[3:5], 16) / 255
        b = int(h[5:7], 16) / 255
        return colorsys.rgb_to_hsv(r, g, b)

    base_h = _hsv(base_full["PRI"])[0]
    acc_h, acc_s, _ = _hsv(accent_hex)
    dh = acc_h - base_h
    grey = acc_s < 0.08

    for key in _ALL_KEYS:
        if key in _HUE_LINKED:
            h, s, v = _hsv(base_full[key])
            if grey:
                s *= 0.15
            r, g, b = colorsys.hsv_to_rgb((h + dh) % 1.0, s, v)
            setattr(C, key, "#{:02x}{:02x}{:02x}".format(
                int(r * 255 + 0.5), int(g * 255 + 0.5), int(b * 255 + 0.5)))
        else:
            setattr(C, key, base_full[key])
    return True


def apply_ui_accent(accent_hex: str) -> bool:
    global _current_accent
    base_full = (_DARK_FULL_DEFAULTS if _current_mode == "dark"
                 else _LIGHT_FULL_DEFAULTS)
    ok = _hue_shift_palette(base_full, accent_hex)
    if ok:
        _current_accent = accent_hex.strip().lower()
    return ok


def current_palette() -> dict[str, str]:
    return {k: getattr(C, k) for k in _HUE_LINKED}


def full_palette() -> dict[str, str]:
    return {k: getattr(C, k) for k in _ALL_KEYS}


def current_theme_mode() -> str:
    return _current_mode


def set_theme_mode(mode: str, accent_hex: str | None = None) -> bool:
    global _current_mode, _current_accent
    if mode not in ("dark", "light"):
        return False
    old_full = full_palette()
    old_mode = _current_mode
    _current_mode = mode

    base_full = _DARK_FULL_DEFAULTS if mode == "dark" else _LIGHT_FULL_DEFAULTS
    target_accent = (accent_hex or _current_accent or base_full["PRI"]).strip().lower()
    if not _hue_shift_palette(base_full, target_accent):
        for k in _ALL_KEYS:
            setattr(C, k, base_full[k])
    _current_accent = target_accent

    new_full = full_palette()
    retheme_all_widgets(old_full, new_full, old_mode, mode)
    return True


def retheme_all_widgets(old: dict[str, str], new: dict[str, str],
                        old_mode: str = "dark", new_mode: str = "dark") -> None:
    mapping = {}
    all_keys = set(old.keys()) | set(new.keys())
    for k in all_keys:
        o = (old.get(k) or "").lower()
        n = (new.get(k) or "").lower()
        if o and n and o != n:
            mapping[o] = n
    if old_mode != new_mode:
        extras = (_EXTRA_DARK_TO_LIGHT if new_mode == "light"
                  else _EXTRA_LIGHT_TO_DARK)
        for o, n in extras.items():
            mapping[o.lower()] = n.lower()
    if not mapping:
        return
    app = QApplication.instance()
    if app is None:
        return
    for w in app.allWidgets():
        try:
            ss = w.styleSheet()
            if ss:
                s2 = ss
                for o, n in mapping.items():
                    if o in s2:
                        s2 = s2.replace(o, n)
                if s2 != ss:
                    w.setStyleSheet(s2)
            if hasattr(w, "refresh_theme_colors"):
                try:
                    w.refresh_theme_colors(mapping)
                except Exception:
                    pass
            w.update()
        except Exception:
            pass


def qcol(h: str, a: int = 255) -> QColor:
    c = QColor(h)
    c.setAlpha(a)
    return c


# ─────────────────────────────────────────────────────────────────────────────
# Base Overlay
# ─────────────────────────────────────────────────────────────────────────────

class _HudOverlay(QWidget):
    def hideEvent(self, e):
        p = self.parentWidget()
        if p is not None:
            p.update(self.geometry())
        super().hideEvent(e)

    def closeEvent(self, e):
        p = self.parentWidget()
        if p is not None:
            p.update(self.geometry())
        super().closeEvent(e)


# ─────────────────────────────────────────────────────────────────────────────
# MetricBar (Left Sidebar)
# ─────────────────────────────────────────────────────────────────────────────

class MetricBar(QWidget):
    def __init__(self, label: str, color: str = C.PRI, parent=None):
        super().__init__(parent)
        self._label = label
        self._color = color
        self._value = 0.0
        self._text = "--"
        self.setFixedHeight(42)
        self.setMinimumWidth(80)

    def set_value(self, pct: float, text: str):
        v = max(0.0, min(100.0, pct))
        if v == self._value and text == self._text:
            return
        self._value = v
        self._text = text
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        if not p.isActive():
            return
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W, H = self.width(), self.height()

        p.setBrush(QBrush(qcol(C.PANEL2)))
        p.setPen(QPen(qcol(C.BORDER_A), 1))
        p.drawRoundedRect(QRectF(1, 1, W - 2, H - 2), 4, 4)

        bar_h = 4
        bar_y = H - bar_h - 6
        bar_w = W - 12
        bar_x = 6
        fill_w = int(bar_w * self._value / 100)

        p.setBrush(QBrush(qcol(C.BAR_BG)))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(QRectF(bar_x, bar_y, bar_w, bar_h), 2, 2)

        if self._value > 85:
            bar_col = qcol(C.RED)
        elif self._value > 65:
            bar_col = qcol(C.ACC2)
        elif self._label == "NET":
            bar_col = qcol(C.GREEN)
        else:
            bar_col = qcol(self._color)

        if fill_w > 0:
            p.setBrush(QBrush(bar_col))
            p.drawRoundedRect(QRectF(bar_x, bar_y, fill_w, bar_h), 2, 2)

        p.setFont(QFont("Courier New", 7, QFont.Weight.Bold))
        p.setPen(QPen(qcol(C.TEXT_DIM), 1))
        p.drawText(QRectF(8, 6, 60, 14),
                   Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                   self._label)

        p.setFont(QFont("Courier New", 9, QFont.Weight.Bold))
        p.setPen(QPen(bar_col if self._text != "--" else qcol(C.ACC), 1))
        p.drawText(QRectF(0, 5, W - 8, 16),
                   Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                   self._text)
        p.end()


# ─────────────────────────────────────────────────────────────────────────────
# HudCanvas
# ─────────────────────────────────────────────────────────────────────────────

class HudCanvas(QWidget):
    def __init__(self, assistant_name: str = "XERO", parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)
        self.setMinimumSize(300, 260)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self.muted = False
        self.speaking = False
        self.state = "INITIALISING"
        self._assistant_name = assistant_name

        self._avatar = None
        try:
            from core.avatar import HoloAvatar  # type: ignore
            self._avatar = HoloAvatar()
        except Exception:
            self._avatar = None

        self.hud_style = "core"
        self._core_phase = 0.0
        self._tick = 0
        self._scale = 1.0
        self._tgt_scale = 1.0
        self._halo = 55.0
        self._tgt_halo = 55.0
        self._last_t = time.time()
        self._step_t = time.time()
        self._blink = True
        self._blink_tick = 0

        self._grid_cache: QPixmap | None = None
        self._grid_key = None
        self._paint_tick = 0

        self._live_amp = 0.0
        self._amp_disp = 0.0
        self._visemes = None
        self._vis_i = None
        self._base_scale = 1.0
        self._base_halo = 55.0

        self._tmr = QTimer(self)
        self._tmr.timeout.connect(self._step)
        self._tmr.start(16)

    def set_state(self, state: str) -> None:
        self.state = state

    def set_speaking(self, speaking: bool) -> None:
        self.speaking = speaking

    def set_muted(self, muted: bool) -> None:
        self.muted = muted
        self.update()

    def set_assistant_name(self, name: str) -> None:
        self._assistant_name = name
        self.update()

    def set_audio_level(self, level: float) -> None:
        try:
            lv = float(level)
        except (TypeError, ValueError):
            return
        lv = max(0.0, min(1.0, lv))
        if lv > self._live_amp:
            self._live_amp = lv

    def _make_grid(self, W: int, H: int) -> QPixmap:
        pm = QPixmap(max(1, W), max(1, H))
        pm.fill(Qt.GlobalColor.transparent)
        gp = QPainter(pm)
        gp.setPen(QPen(qcol(C.PRI_GHO), 1))
        for x in range(0, W, 48):
            for y in range(0, H, 48):
                gp.drawPoint(x, y)
        gp.end()
        return pm

    def _step(self):
        self._tick += 1
        now = time.time()

        self._live_amp *= 0.86
        self._amp_disp += (self._live_amp - self._amp_disp) * 0.45
        amp = self._amp_disp

        dt = now - self._step_t
        self._step_t = now
        self._core_phase += min(0.10, max(0.0, dt))

        if now - self._last_t > (0.12 if self.speaking else 0.5):
            if self.speaking:
                self._base_scale, self._base_halo = 1.03, 122.0
            elif self.muted:
                self._base_scale, self._base_halo = 0.999, 20.0
            else:
                self._base_scale, self._base_halo = 1.004, 58.0
            self._last_t = now

        self._blink_tick += 1
        if self._blink_tick >= 38:
            self._blink = not self._blink
            self._blink_tick = 0
            blinked = True
        else:
            blinked = False

        self._paint_tick = (self._paint_tick + 1) % 6
        active = (self.speaking or amp > 0.02
                  or self.state in ("THINKING", "PROCESSING"))
        if blinked or (self._paint_tick % 2 == 0 if active
                       else self._paint_tick % 3 == 0):
            if self.isVisible():
                self.update()

    def _core_colours(self):
        if self.muted:
            return qcol(C.MUTED_C), qcol(C.MUTED_C)
        if self.speaking:
            return qcol(C.PRI), qcol(C.ACC)
        if self.state in ("THINKING", "PROCESSING"):
            return qcol(C.PRI), qcol(C.ACC2)
        if self.state == "LISTENING":
            return qcol(C.PRI), qcol(C.GREEN)
        return qcol(C.PRI), qcol(C.PRI_DIM)

    def _paint_core(self, p: QPainter, cx: float, cy: float, r: float,
                    W: float = 0.0, H: float = 0.0):
        main, acc = self._core_colours()
        bg = qcol(C.BG)
        amp = self._amp_disp
        t = self._core_phase
        live = (self.speaking or amp > 0.04) and not self.muted

        def blend(col: QColor, a: float) -> QColor:
            k = max(0.0, min(1.0, a))
            return QColor(int(bg.red() + (col.red() - bg.red()) * k),
                          int(bg.green() + (col.green() - bg.green()) * k),
                          int(bg.blue() + (col.blue() - bg.blue()) * k))

        p.setBrush(Qt.BrushStyle.NoBrush)

        if W > 40 and H > 40:
            m, arm = min(W, H) * 0.035, min(W, H) * 0.07
            p.setPen(QPen(blend(main, 0.55), 1.5))
            for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                x = cx + sx * (W / 2 - m)
                y = cy + sy * (H / 2 - m)
                p.drawLine(QLineF(x, y, x - sx * arm, y))
                p.drawLine(QLineF(x, y, x, y - sy * arm))

        lift = 1.0 + 0.55 * amp + (0.18 if self.speaking else 0.0)
        p.setPen(Qt.PenStyle.NoPen)
        for gr, a0 in ((r * 0.70, 0.30), (r * 0.34, 0.34)):
            g = QRadialGradient(cx, cy, gr)
            g.setColorAt(0.00, blend(main, min(0.95, a0 * lift)))
            g.setColorAt(0.50, blend(main, min(0.95, a0 * lift * 0.45)))
            g.setColorAt(1.00, blend(main, 0.0))
            p.setBrush(QBrush(g))
            p.drawEllipse(QRectF(cx - gr, cy - gr, gr * 2, gr * 2))
        p.setBrush(Qt.BrushStyle.NoBrush)

        p.setPen(QPen(blend(main, 0.14), 1))
        gap = r * 0.70
        if W > 40:
            p.drawLine(QLineF(cx - W / 2, cy, cx - gap, cy))
            p.drawLine(QLineF(cx + gap, cy, cx + W / 2, cy))
        if H > 40:
            p.drawLine(QLineF(cx, cy - H / 2, cx, cy - gap))
            p.drawLine(QLineF(cx, cy + gap, cx, cy + H / 2))

        for rr, a in ((1.00, 0.30), (0.93, 0.16)):
            rad = r * rr
            p.setPen(QPen(blend(main, a), 1))
            p.drawEllipse(QRectF(cx - rad, cy - rad, rad * 2, rad * 2))

        major, minor = [], []
        for i in range(72):
            a = math.radians(i * 5.0)
            ca, sa = math.cos(a), math.sin(a)
            if i % 3 == 0:
                major.append(QLineF(cx + ca * r * 0.885, cy + sa * r * 0.885,
                                    cx + ca * r * 0.985, cy + sa * r * 0.985))
            else:
                minor.append(QLineF(cx + ca * r * 0.945, cy + sa * r * 0.945,
                                    cx + ca * r * 0.985, cy + sa * r * 0.985))
        p.setPen(QPen(blend(main, 0.42), 1.2))
        p.drawLines(major)
        p.setPen(QPen(blend(main, 0.18), 1))
        p.drawLines(minor)

        rate = 1.0 + (1.9 if self.state in ("THINKING", "PROCESSING") else 0.0) \
                   + (1.2 if self.speaking else 0.0)
        for k, (rr, span, count, dirn, col, a, wid) in enumerate((
                (0.955, 118, 2, +1, acc, 0.75, 2.0),
                (0.845, 82, 3, -1, main, 0.38, 1.3),
                (0.760, 150, 1, +1, acc, 0.45, 1.6),
                (0.660, 64, 4, -1, main, 0.26, 1.1),
                (0.545, 128, 2, +1, main, 0.30, 1.2))):
            rad = r * rr
            p.setPen(QPen(blend(col, a), wid))
            box = QRectF(cx - rad, cy - rad, rad * 2, rad * 2)
            base = (t * rate * (9 + k * 6) * dirn) % 360.0
            for sgm in range(count):
                p.drawArc(box, int((base + sgm * (360.0 / count)) * 16),
                          int(span * 16))

        n = 60
        ring = r * 0.44
        spikes = []
        for i in range(n):
            a = math.radians(i * (360.0 / n))
            ca, sa = math.cos(a), math.sin(a)
            wob = 0.5 + 0.5 * math.sin(t * 2.3 + i * 0.42)
            h = r * (0.14 + (0.14 * amp * wob if live else 0.0))
            spikes.append(QLineF(cx + ca * ring, cy + sa * ring,
                                 cx + ca * (ring + h), cy + sa * (ring + h)))
        p.setPen(QPen(blend(acc if (live or self.speaking) else main, 0.75), 1.8))
        p.drawLines(spikes)

        inner = r * 0.38
        p.setPen(QPen(blend(acc if self.speaking else main, 0.45 + 0.4 * amp), 1.5))
        p.drawEllipse(QRectF(cx - inner, cy - inner, inner * 2, inner * 2))

        name = self._assistant_name or ""
        if name:
            f = QFont("Courier New", 16, QFont.Weight.Bold)
            p.setFont(f)
            p.setPen(QPen(qcol(C.WHITE, 230), 1))
            p.drawText(QRectF(cx - r, cy - 18, r * 2, 36),
                       Qt.AlignmentFlag.AlignCenter, name)

    def paintEvent(self, _):
        p = QPainter(self)
        if not p.isActive():
            return
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), qcol(C.BG))

        W, H = self.width(), self.height()
        cx, cy = W / 2, H / 2

        gkey = (W, H, C.PRI_GHO)
        if self._grid_cache is None or self._grid_key != gkey:
            self._grid_cache = self._make_grid(W, H)
            self._grid_key = gkey
        p.drawPixmap(0, 0, self._grid_cache)

        _band_h = H - 65.0
        _r = min(W * 0.42, _band_h * 0.42)
        self._paint_core(p, cx, _band_h / 2.0 + 10.0, _r, W, _band_h)

        sy = H - 52.0
        if self.muted:
            txt, col = "●  MUTED", qcol(C.MUTED_C)
        elif self.speaking:
            txt, col = "●  SPEAKING", qcol(C.ACC)
        elif self.state == "THINKING":
            sym = "◈" if self._blink else "◇"
            txt, col = f"{sym}  THINKING", qcol(C.ACC2)
        elif self.state == "PROCESSING":
            sym = "▷" if self._blink else "▶"
            txt, col = f"{sym}  PROCESSING", qcol(C.ACC2)
        elif self.state == "LISTENING":
            sym = "●" if self._blink else "○"
            txt, col = f"{sym}  LISTENING", qcol(C.GREEN)
        else:
            sym = "●" if self._blink else "○"
            txt, col = f"{sym}  {self.state}", qcol(C.PRI)

        p.setPen(QPen(col, 1))
        p.setFont(QFont("Courier New", 10, QFont.Weight.Bold))
        p.drawText(QRectF(0, sy, W, 22), Qt.AlignmentFlag.AlignCenter, txt)

        wy = sy + 24
        N, bw = 32, 6
        wx0 = (W - N * bw) / 2
        amp = self._amp_disp
        mid = (N - 1) / 2.0
        for i in range(N):
            if self.muted:
                hgt, cl = 2, qcol(C.MUTED_C)
            else:
                env = (1.0 - abs(i - mid) / mid) ** 0.7
                shimmer = 0.55 + 0.45 * math.sin(self._tick * 0.18 + i * 0.7)
                idle = 3.0 + 2.0 * math.sin(self._tick * 0.09 + i * 0.6)
                hgt = int(max(2, min(18, idle + amp * 16.0 * env * shimmer)))
                cl = qcol(C.PRI) if (amp > 0.05 and hgt > 8) else qcol(C.BORDER_B)
            p.fillRect(QRectF(wx0 + i * bw, wy + 14 - hgt, bw - 1, hgt), cl)

        p.end()


# ─────────────────────────────────────────────────────────────────────────────
# LogWidget
# ─────────────────────────────────────────────────────────────────────────────

class LogWidget(QTextEdit):
    _sig = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setReadOnly(True)
        self.document().setMaximumBlockCount(800)
        self.setFont(QFont("Courier New", 9))
        self.setStyleSheet(f"""
            QTextEdit {{
                background: {C.PANEL};
                color: {C.PRI};
                border: 1px solid {C.BORDER};
                border-radius: 4px;
                padding: 8px;
                selection-background-color: {C.PRI_GHO};
            }}
            QScrollBar:vertical {{
                background: {C.BG};
                width: 8px;
                border: none;
            }}
            QScrollBar::handle:vertical {{
                background: {C.BORDER_B};
                border-radius: 4px;
                min-height: 20px;
            }}
        """)
        self._queue: list[str] = []
        self._typing = False
        self._text = ""
        self._pos = 0
        self._tag = "sys"
        self._ai_name_lc = "xero"
        self._tmr = QTimer(self)
        self._tmr.timeout.connect(self._step)
        self._sig.connect(self._enqueue)

    def refresh_theme_colors(self, color_map: dict[str, str]):
        try:
            doc = self.document()
            block = doc.begin()
            while block.isValid():
                it = block.begin()
                while not it.atEnd():
                    frag = it.fragment()
                    if frag.isValid():
                        fmt = frag.charFormat()
                        col = fmt.foreground().color()
                        if col.isValid():
                            old_hex = col.name().lower()
                            if old_hex in color_map:
                                cur = QTextCursor(doc)
                                cur.setPosition(frag.position())
                                cur.setPosition(frag.position() + frag.length(),
                                                QTextCursor.MoveMode.KeepAnchor)
                                f2 = cur.charFormat()
                                f2.setForeground(QBrush(QColor(color_map[old_hex])))
                                cur.setCharFormat(f2)
                    it += 1
                block = block.next()
        except Exception:
            pass

    def set_assistant_name(self, name: str) -> None:
        self._ai_name_lc = (name or "XERO").lower()

    def append_log(self, text: str):
        self._sig.emit(text)

    def _enqueue(self, text: str):
        self._queue.append(text)
        if not self._typing:
            self._next()

    def _next(self):
        if not self._queue:
            self._typing = False
            return
        self._typing = True
        self._text = self._queue.pop(0)
        self._pos = 0
        tl = self._text.lower()
        _ai_pfx = f"{self._ai_name_lc}:"
        if tl.startswith("you:"):
            self._tag = "you"
        elif tl.startswith(_ai_pfx) or tl.startswith("xero:"):
            self._tag = "ai"
        elif tl.startswith("file:"):
            self._tag = "file"
        elif "err" in tl:
            self._tag = "err"
        else:
            self._tag = "sys"
        self._tmr.start(4)

    def _step(self):
        if self._pos < len(self._text):
            ch = self._text[self._pos]
            cur = self.textCursor()
            fmt = cur.charFormat()
            col = {
                "you": qcol(C.WHITE),
                "ai": qcol(C.PRI),
                "err": qcol(C.RED),
                "file": qcol(C.GREEN),
                "sys": qcol(C.TEXT_MED),
            }.get(self._tag, qcol(C.TEXT))
            fmt.setForeground(QBrush(col))
            cur.movePosition(cur.MoveOperation.End)
            cur.insertText(ch, fmt)
            self.setTextCursor(cur)
            self.ensureCursorVisible()
            self._pos += 1
        else:
            self._tmr.stop()
            cur = self.textCursor()
            cur.movePosition(cur.MoveOperation.End)
            cur.insertText("\n")
            self.setTextCursor(cur)
            self.ensureCursorVisible()
            QTimer.singleShot(15, self._next)


# ─────────────────────────────────────────────────────────────────────────────
# News Panel
# ─────────────────────────────────────────────────────────────────────────────

class NewsPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            NewsPanel {{
                background: {C.PANEL};
                border: 1px solid {C.BORDER};
                border-radius: 4px;
            }}
        """)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(10, 6, 10, 8)
        lay.setSpacing(6)

        hdr = QHBoxLayout()
        title = QLabel("◆ NEWS — TOP WORLD NEWS TODAY")
        title.setFont(QFont("Courier New", 8, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {C.PRI}; background: transparent; border: none;")
        hdr.addWidget(title)
        hdr.addStretch()
        self._time_lbl = QLabel(time.strftime("%H:%M:%S"))
        self._time_lbl.setFont(QFont("Courier New", 8))
        self._time_lbl.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
        hdr.addWidget(self._time_lbl)

        dismiss_btn = QPushButton("DISMISS  ✕")
        dismiss_btn.setFixedHeight(22)
        dismiss_btn.setFont(QFont("Courier New", 7, QFont.Weight.Bold))
        dismiss_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        dismiss_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent; color: {C.TEXT_MED};
                border: 1px solid {C.BORDER}; border-radius: 3px;
                padding: 0 8px;
            }}
            QPushButton:hover {{ color: {C.RED}; border-color: {C.RED}; }}
        """)
        dismiss_btn.clicked.connect(self.hide)
        hdr.addWidget(dismiss_btn)
        lay.addLayout(hdr)

        self._text = QTextEdit()
        self._text.setReadOnly(True)
        self._text.setFont(QFont("Courier New", 8))
        self._text.setStyleSheet(f"""
            QTextEdit {{
                background: {C.PANEL2};
                color: {C.TEXT};
                border: 1px solid {C.BORDER_A};
                border-radius: 3px;
                padding: 6px;
            }}
            QScrollBar:vertical {{
                background: {C.BG}; width: 6px; border: none;
            }}
            QScrollBar::handle:vertical {{
                background: {C.BORDER_B}; border-radius: 3px;
            }}
        """)
        self._text.setFixedHeight(125)
        lay.addWidget(self._text)

    def set_news(self, text: str):
        self._text.setPlainText(text)
        self._time_lbl.setText(time.strftime("%H:%M:%S"))


# ─────────────────────────────────────────────────────────────────────────────
# HueWheel
# ─────────────────────────────────────────────────────────────────────────────

class HueWheel(QWidget):
    hue_picked = pyqtSignal(str)
    hue_committed = pyqtSignal(str)
    _RING = 16

    def __init__(self, initial_hex: str = DEFAULT_UI_COLOR, parent=None):
        super().__init__(parent)
        self.setFixedSize(130, 130)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._hue = 0.53
        self._drag = False
        self.set_color(initial_hex)

    def color(self) -> str:
        return QColor.fromHsvF(self._hue, 1.0, 1.0).name()

    def set_color(self, hex_str: str):
        c = QColor((hex_str or "").strip())
        if c.isValid() and c.hsvHueF() >= 0:
            self._hue = c.hsvHueF()
            self.update()

    def _ring_rect(self) -> QRectF:
        m = self._RING / 2 + 3
        return QRectF(self.rect()).adjusted(m, m, -m, -m)

    def _hue_from_pos(self, pos: QPointF) -> float:
        c = QRectF(self.rect()).center()
        dx = pos.x() - c.x()
        dy = c.y() - pos.y()
        ang = math.atan2(dy, dx)
        return (ang / (2 * math.pi)) % 1.0

    def paintEvent(self, _):
        p = QPainter(self)
        if not p.isActive():
            return
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self._ring_rect()
        center = rect.center()

        grad = QConicalGradient(center, 0)
        for i in range(0, 361, 20):
            grad.setColorAt(i / 360.0, QColor.fromHsvF((i % 360) / 360.0, 1.0, 1.0))
        p.setPen(QPen(QBrush(grad), self._RING))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(rect)

        preview = QColor.fromHsvF(self._hue, 1.0, 1.0)
        inner = rect.adjusted(28, 28, -28, -28)
        p.setPen(QPen(qcol(C.BORDER_B), 1))
        p.setBrush(QBrush(preview))
        p.drawEllipse(inner)

        r = rect.width() / 2
        ang = self._hue * 2 * math.pi
        hx = center.x() + r * math.cos(ang)
        hy = center.y() - r * math.sin(ang)
        p.setPen(QPen(QColor("#00060a"), 2))
        p.setBrush(QBrush(QColor("#ffffff")))
        p.drawEllipse(QPointF(hx, hy), 7.0, 7.0)
        p.end()

    def mousePressEvent(self, e):
        self._drag = True
        self._hue = self._hue_from_pos(e.position())
        self.update()
        self.hue_picked.emit(self.color())

    def mouseMoveEvent(self, e):
        if self._drag:
            self._hue = self._hue_from_pos(e.position())
            self.update()
            self.hue_picked.emit(self.color())

    def mouseReleaseEvent(self, e):
        if self._drag:
            self._drag = False
            self.hue_committed.emit(self.color())


# ─────────────────────────────────────────────────────────────────────────────
# Sub-panels
# ─────────────────────────────────────────────────────────────────────────────

class PluginManagerPanel(QWidget):
    toggled = pyqtSignal(str, bool)

    def __init__(self, plugins: list[dict], get_enabled=None, set_enabled=None, parent=None):
        super().__init__(parent)
        self._get_enabled = get_enabled or (lambda n: True)
        self._set_enabled = set_enabled or (lambda n, v: None)
        self.setStyleSheet("background: transparent;")

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        if not plugins:
            empty = QLabel("No plugins found.")
            empty.setFont(QFont("Courier New", 8))
            empty.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent;")
            lay.addWidget(empty)

        for p in plugins:
            row = QHBoxLayout()
            lbl = QLabel(p["name"] if p["valid"] else f"{p['name']} (⚠ broken)")
            lbl.setFont(QFont("Courier New", 8))
            lbl.setStyleSheet(f"color: {C.TEXT if p['valid'] else C.TEXT_DIM}; background: transparent;")
            lbl.setToolTip(p.get("description", "") or p.get("error", ""))
            row.addWidget(lbl, 1)

            btn = QPushButton()
            btn.setFixedSize(70, 24)
            btn.setFont(QFont("Courier New", 7, QFont.Weight.Bold))
            if not p["valid"]:
                btn.setText("BROKEN")
                btn.setEnabled(False)
                btn.setStyleSheet(f"""
                    QPushButton {{ background: transparent; color: {C.TEXT_DIM};
                        border: 1px solid {C.BORDER}; border-radius: 3px; }}
                """)
            else:
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                self._style_btn(btn, p["enabled"])
                btn.clicked.connect(lambda _, name=p["name"], b=btn: self._toggle(name, b))
            row.addWidget(btn)
            lay.addLayout(row)
        lay.addStretch()

    def _style_btn(self, btn, on):
        if on:
            btn.setText("ON")
            btn.setStyleSheet(f"""
                QPushButton {{ background: #001a08; color: {C.GREEN};
                    border: 1px solid {C.GREEN_D}; border-radius: 3px; }}
            """)
        else:
            btn.setText("OFF")
            btn.setStyleSheet(f"""
                QPushButton {{ background: transparent; color: {C.TEXT_DIM};
                    border: 1px solid {C.BORDER}; border-radius: 3px; }}
            """)

    def _toggle(self, name, btn):
        nv = not self._get_enabled(name)
        self._set_enabled(name, nv)
        self._style_btn(btn, nv)
        self.toggled.emit(name, nv)


class MemoryPanel(QWidget):
    def __init__(self, entries_fn=None, forget_fn=None, parent=None):
        super().__init__(parent)
        self._entries_fn = entries_fn or (lambda: [])
        self._forget_fn = forget_fn or (lambda k, c: None)
        self.setStyleSheet("background: transparent;")
        self._lay = QVBoxLayout(self)
        self._lay.setContentsMargins(0, 0, 0, 0)
        self._lay.setSpacing(4)
        self.rebuild()

    def rebuild(self):
        while self._lay.count():
            it = self._lay.takeAt(0)
            w = it.widget()
            if w:
                w.hide()
                w.deleteLater()
        rows = self._entries_fn()
        if not rows:
            e = QLabel("Nothing stored yet.")
            e.setFont(QFont("Courier New", 9))
            e.setStyleSheet(f"color: {C.TEXT_MED}; background: transparent;")
            self._lay.addWidget(e)
            self._lay.addStretch()
            return
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(f"QScrollArea {{ border: 1px solid {C.BORDER}; background: transparent; }}")
        inner = QWidget()
        inner.setStyleSheet("background: transparent;")
        ilay = QVBoxLayout(inner)
        for r in rows:
            line = QHBoxLayout()
            txt = QLabel(f"<b>{r['key'].replace('_', ' ')}</b> — {r['value']}")
            txt.setWordWrap(True)
            txt.setFont(QFont("Courier New", 8))
            txt.setStyleSheet(f"color: {C.TEXT}; background: transparent;")
            line.addWidget(txt, 1)

            rm = QPushButton("✕")
            rm.setFixedSize(20, 20)
            rm.setCursor(Qt.CursorShape.PointingHandCursor)
            rm.setStyleSheet(f"""
                QPushButton {{ background: transparent; color: {C.TEXT_DIM};
                    border: 1px solid {C.BORDER}; border-radius: 3px; }}
                QPushButton:hover {{ color: {C.RED}; border-color: {C.RED}; }}
            """)
            rm.clicked.connect(lambda _=False, c=r["category"], k=r["key"]: self._forget(c, k))
            line.addWidget(rm)
            holder = QWidget(); holder.setStyleSheet("background: transparent;")
            holder.setLayout(line)
            ilay.addWidget(holder)
        ilay.addStretch()
        scroll.setWidget(inner)
        self._lay.addWidget(scroll)

    def _forget(self, cat, key):
        self._forget_fn(key, cat)
        QTimer.singleShot(0, self.rebuild)


class AudioPanel(QWidget):
    picked = pyqtSignal()

    def __init__(self, list_devices=None, get_in=None, get_out=None,
                 save_in=None, save_out=None, default_label="(System Default)", parent=None):
        super().__init__(parent)
        self._list_devices = list_devices or (lambda kind: [])
        self._get_in = get_in or (lambda: "")
        self._get_out = get_out or (lambda: "")
        self._save_in = save_in or (lambda v: None)
        self._save_out = save_out or (lambda v: None)
        self._default_lbl = default_label
        self.setStyleSheet("background: transparent;")

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        _css = (f"QComboBox {{ background: #000d12; color: {C.TEXT}; "
                f"border: 1px solid {C.BORDER}; border-radius: 3px; padding: 4px 8px; }}")

        def _row(lbl_text, kind, cur):
            cap = QLabel(lbl_text)
            cap.setFont(QFont("Courier New", 8))
            cap.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent;")
            lay.addWidget(cap)
            box = QComboBox()
            box.setFont(QFont("Courier New", 9))
            box.setFixedHeight(28)
            box.setStyleSheet(_css)
            box.addItem(self._default_lbl, "")
            for n in self._list_devices(kind):
                box.addItem(n, n)
            idx = box.findData(cur) if cur else 0
            box.setCurrentIndex(idx if idx >= 0 else 0)
            if cur and idx < 0:
                box.addItem(f"{cur} (not connected)", cur)
                box.setCurrentIndex(box.count() - 1)
            lay.addWidget(box)
            return box

        self._in_box = _row("MICROPHONE", "input", self._get_in())
        self._out_box = _row("SPEAKERS", "output", self._get_out())
        lay.addStretch()

    def apply(self):
        ni = self._in_box.currentData() or ""
        no = self._out_box.currentData() or ""
        changed = (ni != self._get_in()) or (no != self._get_out())
        self._save_in(ni); self._save_out(no)
        if changed:
            self.picked.emit()


class PluginSettingsPanel(QWidget):
    _test_done = pyqtSignal(str, bool, str)

    def __init__(self, sections: list[dict], parent=None):
        super().__init__(parent)
        self._sections = sections or []
        self._widgets = {}
        self._types = {}
        self._status_labels = {}
        self._test_done.connect(self._on_test_done)
        self.setStyleSheet("background: transparent;")

        self._fs = (f"QLineEdit {{ background: #000d12; color: {C.TEXT}; "
                    f"border: 1px solid {C.BORDER}; border-radius: 3px; padding: 4px 8px; }}")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)

        if not self._sections:
            l = QLabel("No configurable plugins.")
            l.setFont(QFont("Courier New", 9))
            l.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent;")
            lay.addWidget(l)
        else:
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setStyleSheet("QScrollArea { background: transparent; border: none; }")
            inner = QWidget(); inner.setStyleSheet("background: transparent;")
            form = QVBoxLayout(inner)
            for sec in self._sections:
                form.addWidget(self._build_sec(sec))
            form.addStretch()
            scroll.setWidget(inner)
            lay.addWidget(scroll)

    def _build_sec(self, sec):
        ns = sec["namespace"]
        box = QWidget(); box.setStyleSheet("background: transparent;")
        v = QVBoxLayout(box); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(4)

        ttl = QLabel(sec.get("title", ns.upper()))
        ttl.setFont(QFont("Courier New", 9, QFont.Weight.Bold))
        ttl.setStyleSheet(f"color: {C.PRI}; background: transparent;")
        v.addWidget(ttl)

        saved = {}
        if sec.get("load"):
            try:
                saved = sec["load"](ns) or {}
            except Exception:
                saved = {}

        for f in sec.get("fields", []):
            key = f["key"]
            ftype = f.get("type", "text")
            val = saved.get(key, f.get("default", ""))
            row = QHBoxLayout()
            lbl = QLabel(f.get("label", key))
            lbl.setFixedWidth(110)
            lbl.setFont(QFont("Courier New", 8))
            lbl.setStyleSheet(f"color: {C.TEXT_MED}; background: transparent;")
            row.addWidget(lbl)

            if ftype == "bool":
                w = QCheckBox()
                w.setChecked(bool(val))
            elif ftype == "choice":
                w = QComboBox()
                w.setStyleSheet(self._fs)
                for o in f.get("options", []):
                    w.addItem(str(o), o)
                idx = w.findData(val)
                if idx >= 0:
                    w.setCurrentIndex(idx)
            else:
                w = QLineEdit(str(val))
                w.setStyleSheet(self._fs)
                if ftype == "password":
                    w.setEchoMode(QLineEdit.EchoMode.Password)
                elif ftype == "int":
                    w.setValidator(QIntValidator())

            self._widgets[(ns, key)] = w
            self._types[(ns, key)] = ftype
            row.addWidget(w, 1)
            v.addLayout(row)

        if sec.get("test"):
            tr = QHBoxLayout()
            tb = QPushButton("TEST")
            tb.setFixedSize(70, 24)
            tb.setCursor(Qt.CursorShape.PointingHandCursor)
            tb.setStyleSheet(f"""
                QPushButton {{ background: transparent; color: {C.ACC2};
                    border: 1px solid {C.ACC2}; border-radius: 3px; }}
            """)
            tb.clicked.connect(lambda _=False, s=sec: self._on_test(s))
            tr.addWidget(tb)
            st = QLabel("")
            st.setFont(QFont("Courier New", 8))
            st.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent;")
            self._status_labels[ns] = st
            tr.addWidget(st, 1)
            v.addLayout(tr)

        return box

    def _collect(self, ns):
        res = {}
        for (n, k), w in self._widgets.items():
            if n != ns:
                continue
            t = self._types[(n, k)]
            if t == "int":
                try: res[k] = int(w.text() or 0)
                except Exception: res[k] = 0
            elif t == "bool":
                res[k] = w.isChecked()
            elif t == "choice":
                res[k] = w.currentData()
            else:
                res[k] = w.text()
        return res

    def _on_test(self, sec):
        ns = sec["namespace"]
        fn = sec.get("test")
        if not fn:
            return
        vals = self._collect(ns)
        lbl = self._status_labels.get(ns)
        if lbl:
            lbl.setText("⏳ testing…")

        def _run():
            try:
                r = fn(ns, vals)
                ok, msg = r if isinstance(r, tuple) else (bool(r), "")
            except Exception as e:
                ok, msg = False, str(e)
            self._test_done.emit(ns, ok, msg)

        threading.Thread(target=_run, daemon=True).start()

    def _on_test_done(self, ns, ok, msg):
        lbl = self._status_labels.get(ns)
        if lbl:
            lbl.setText(("✓ " if ok else "✗ ") + msg)
            lbl.setStyleSheet(f"color: {C.GREEN if ok else C.RED}; background: transparent;")

    def save_all(self):
        for sec in self._sections:
            ns = sec["namespace"]
            if sec.get("save"):
                try:
                    sec["save"](ns, self._collect(ns))
                except Exception:
                    pass


# ═════════════════════════════════════════════════════════════════════════════
# SystemPanel (Settings → SYSTEM tab)
# Shows Windows / macOS / Linux selector. Future goal — currently display only.
# ═════════════════════════════════════════════════════════════════════════════

class SystemPanel(QWidget):
    changed = pyqtSignal(str)

    def __init__(self, selected: str = "windows", parent=None):
        super().__init__(parent)
        self._selected = selected
        self._btns: dict[str, QPushButton] = {}
        self.setStyleSheet("background: transparent;")

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(10)

        lbl = QLabel("OPERATING SYSTEM")
        lbl.setFont(QFont("Courier New", 8))
        lbl.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent;")
        lay.addWidget(lbl)

        row = QHBoxLayout()
        row.setSpacing(6)
        for key, label in [("windows", "⊞  Windows"),
                           ("mac", "  macOS"),
                           ("linux", "🐧  Linux")]:
            btn = QPushButton(label)
            btn.setFont(QFont("Courier New", 9, QFont.Weight.Bold))
            btn.setFixedHeight(32)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _, k=key: self._select(k))
            row.addWidget(btn)
            self._btns[key] = btn
        lay.addLayout(row)

        note = QLabel(
            "Future feature — used for OS-specific commands, shortcuts, and "
            "file paths. Currently for display only."
        )
        note.setWordWrap(True)
        note.setFont(QFont("Courier New", 7))
        note.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent;")
        lay.addWidget(note)
        lay.addStretch()

        self._select(selected)

    def _select(self, key: str):
        self._selected = key
        pal = {"windows": (C.PRI, "#001a22"),
               "mac":     (C.ACC2, "#1a1400"),
               "linux":   (C.GREEN, "#001a0d")}
        for k, btn in self._btns.items():
            if k == key:
                fg, bg = pal[k]
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background: {fg}; color: {bg};
                        border: none; border-radius: 3px; font-weight: bold;
                    }}
                """)
            else:
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background: transparent; color: {C.TEXT_DIM};
                        border: 1px solid {C.BORDER}; border-radius: 3px;
                    }}
                    QPushButton:hover {{ color: {C.TEXT}; border: 1px solid {C.BORDER_B}; }}
                """)
        self.changed.emit(key)

    def selected(self) -> str:
        return self._selected


# ─────────────────────────────────────────────────────────────────────────────
# SettingsDialog — tabs: APPEARANCE, SYSTEM, PLUGINS, MEMORY, AUDIO, PLUGIN CONFIG
# ─────────────────────────────────────────────────────────────────────────────

class SettingsDialog(_HudOverlay):
    saved = pyqtSignal(str, str, str, str, str, bool)
    audio_changed = pyqtSignal()

    _W, _H = 580, 650

    def __init__(self, assistant_name="XERO", user_name="",
                 ui_color=DEFAULT_UI_COLOR, voice="",
                 available_voices=None, plugins=None,
                 memory_entries_fn=None, forget_fn=None,
                 audio_kwargs=None, plugin_sections=None,
                 wake_word="Hey XERO", push_to_talk=False,
                 os_name="windows",
                 parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(f"""
            SettingsDialog {{
                background: rgba(0, 6, 10, 248);
                border: 1px solid {C.BORDER_B};
                border-radius: 6px;
            }}
        """)
        self.setFixedSize(self._W, self._H)

        self._sel_voice = voice
        self._voice_btns = {}
        self._ptt_on = bool(push_to_talk)
        self.on_preview = None

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(10)

        hdr = QLabel("⚙  SETTINGS — XERO")
        hdr.setFont(QFont("Courier New", 12, QFont.Weight.Bold))
        hdr.setStyleSheet(f"color: {C.PRI}; background: transparent;")
        root.addWidget(hdr)

        tab_row = QHBoxLayout()
        tab_row.setSpacing(4)
        self._tabs: dict[str, QPushButton] = {}
        for key, label in [
            ("appearance", "APPEARANCE"),
            ("system",     "SYSTEM"),
            ("plugins",    "PLUGINS"),
            ("memory",     "MEMORY"),
            ("audio",      "AUDIO"),
            ("plugin_cfg", "PLUGIN CONFIG"),
        ]:
            b = QPushButton(label)
            b.setFixedHeight(28)
            b.setFont(QFont("Courier New", 8, QFont.Weight.Bold))
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _, k=key: self._switch_tab(k))
            self._tabs[key] = b
            tab_row.addWidget(b)
        root.addLayout(tab_row)

        self._stack = QStackedWidget()
        self._stack.setStyleSheet("background: transparent;")
        root.addWidget(self._stack, 1)

        # 0 — Appearance
        self._stack.addWidget(self._build_appearance_page(
            assistant_name, user_name, ui_color, voice,
            available_voices or [], wake_word))

        # 1 — System
        self._system_panel = SystemPanel(os_name, parent=None)
        self._stack.addWidget(self._system_panel)

        # 2 — Plugins
        self._plugins_panel = PluginManagerPanel(plugins or [])
        self._stack.addWidget(self._plugins_panel)

        # 3 — Memory
        self._memory_panel = MemoryPanel(memory_entries_fn, forget_fn)
        self._stack.addWidget(self._memory_panel)

        # 4 — Audio
        self._audio_panel = AudioPanel(**(audio_kwargs or {}))
        self._audio_panel.picked.connect(self.audio_changed.emit)
        self._stack.addWidget(self._audio_panel)

        # 5 — Plugin Config
        self._plugin_cfg_panel = PluginSettingsPanel(plugin_sections or [])
        self._stack.addWidget(self._plugin_cfg_panel)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        apply_btn = QPushButton("▸  APPLY CHANGES")
        apply_btn.setFixedHeight(34)
        apply_btn.setFont(QFont("Courier New", 9, QFont.Weight.Bold))
        apply_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        apply_btn.setStyleSheet(f"""
            QPushButton {{ background: transparent; color: {C.PRI};
                border: 1px solid {C.PRI_DIM}; border-radius: 3px; }}
            QPushButton:hover {{ background: {C.PRI_GHO}; border-color: {C.PRI}; }}
        """)
        apply_btn.clicked.connect(self._save)
        btn_row.addWidget(apply_btn)

        cancel_btn = QPushButton("CLOSE")
        cancel_btn.setFixedHeight(34)
        cancel_btn.setFont(QFont("Courier New", 9))
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_btn.setStyleSheet(f"""
            QPushButton {{ background: transparent; color: {C.TEXT_MED};
                border: 1px solid {C.BORDER}; border-radius: 3px; }}
            QPushButton:hover {{ color: {C.TEXT}; border-color: {C.BORDER_B}; }}
        """)
        cancel_btn.clicked.connect(self._cancel)
        btn_row.addWidget(cancel_btn)
        root.addLayout(btn_row)

        self._switch_tab("appearance")

    def _build_appearance_page(self, name, user, color, voice, voices, wake_word):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { background: transparent; border: none; }")

        page = QWidget()
        page.setStyleSheet("background: transparent;")
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 4, 4, 4)
        lay.setSpacing(7)

        def _lbl(txt, fs=8, color=C.TEXT_DIM):
            w = QLabel(txt)
            w.setFont(QFont("Courier New", fs))
            w.setStyleSheet(f"color: {color}; background: transparent;")
            return w

        _fs = (f"QLineEdit {{ background: #000d12; color: {C.TEXT}; "
               f"border: 1px solid {C.BORDER}; border-radius: 3px; padding: 4px 8px; }}")

        lay.addWidget(_lbl("ASSISTANT NAME"))
        self._name_input = QLineEdit(name)
        self._name_input.setFont(QFont("Courier New", 9))
        self._name_input.setFixedHeight(30)
        self._name_input.setStyleSheet(_fs)
        lay.addWidget(self._name_input)

        lay.addWidget(_lbl("YOUR NAME"))
        self._user_input = QLineEdit(user)
        self._user_input.setPlaceholderText("e.g. Tony")
        self._user_input.setFont(QFont("Courier New", 9))
        self._user_input.setFixedHeight(30)
        self._user_input.setStyleSheet(_fs)
        lay.addWidget(self._user_input)

        lay.addWidget(_lbl("WAKE WORD  (future feature)"))
        self._wake_input = QLineEdit(wake_word or "Hey XERO")
        self._wake_input.setPlaceholderText("e.g. Hey XERO")
        self._wake_input.setFont(QFont("Courier New", 9))
        self._wake_input.setFixedHeight(30)
        self._wake_input.setStyleSheet(_fs)
        lay.addWidget(self._wake_input)

        ptt_row = QHBoxLayout()
        ptt_row.setSpacing(8)
        ptt_row.addWidget(_lbl("PUSH-TO-TALK"))
        ptt_row.addStretch()
        self._ptt_btn = QPushButton()
        self._ptt_btn.setFixedSize(90, 26)
        self._ptt_btn.setFont(QFont("Courier New", 8, QFont.Weight.Bold))
        self._ptt_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._ptt_btn.clicked.connect(self._toggle_ptt)
        self._style_ptt_btn()
        ptt_row.addWidget(self._ptt_btn)
        lay.addLayout(ptt_row)

        if voices:
            lay.addWidget(_lbl("ASSISTANT VOICE"))
            if not self._sel_voice or self._sel_voice not in voices:
                self._sel_voice = voices[0]
            vgrid = QGridLayout()
            vgrid.setSpacing(4)
            for i, v in enumerate(voices):
                b = QPushButton(v)
                b.setCheckable(True)
                b.setFixedHeight(26)
                b.setFont(QFont("Courier New", 8, QFont.Weight.Bold))
                b.setCursor(Qt.CursorShape.PointingHandCursor)
                b.clicked.connect(lambda _=False, n=v: self._pick_voice(n))
                self._voice_btns[v] = b
                vgrid.addWidget(b, i // 4, i % 4)
            lay.addLayout(vgrid)
            self._refresh_voice_btns()

        ch = QHBoxLayout()
        ch.addWidget(_lbl("UI ACCENT COLOUR — drag the handle or pick preset"))
        ch.addStretch()
        df = QPushButton("DEFAULT")
        df.setFixedSize(60, 20)
        df.setFont(QFont("Courier New", 7, QFont.Weight.Bold))
        df.setCursor(Qt.CursorShape.PointingHandCursor)
        df.setStyleSheet(f"""
            QPushButton {{ background: transparent; color: {C.TEXT_MED};
                border: 1px solid {C.BORDER}; border-radius: 3px; }}
        """)
        df.clicked.connect(lambda: self._set_color(DEFAULT_UI_COLOR))
        ch.addWidget(df)
        lay.addLayout(ch)

        self._initial_color = (color or DEFAULT_UI_COLOR).strip().lower()
        self._sel_color = self._initial_color

        preset_row = QHBoxLayout()
        preset_row.setSpacing(4)
        for label, hex_val in PRESET_ACCENT_COLORS:
            sw = QPushButton()
            sw.setFixedSize(28, 24)
            sw.setToolTip(label)
            sw.setCursor(Qt.CursorShape.PointingHandCursor)
            sw.setStyleSheet(f"""
                QPushButton {{
                    background: {hex_val};
                    border: 1px solid {C.WHITE};
                    border-radius: 3px;
                }}
                QPushButton:hover {{ border: 2px solid {C.WHITE}; }}
            """)
            sw.clicked.connect(lambda _=False, h=hex_val: self._set_color(h))
            preset_row.addWidget(sw)
        preset_row.addStretch()
        lay.addLayout(preset_row)

        wr = QHBoxLayout()
        self._wheel = HueWheel(self._sel_color)
        wr.addStretch(); wr.addWidget(self._wheel); wr.addStretch()
        lay.addLayout(wr)
        self._wheel.hue_picked.connect(self._on_wheel_pick)
        self._wheel.hue_committed.connect(self._on_wheel_commit)

        self._hex_input = QLineEdit(self._sel_color)
        self._hex_input.setFont(QFont("Courier New", 9))
        self._hex_input.setFixedHeight(28)
        self._hex_input.setStyleSheet(_fs)
        self._hex_input.textEdited.connect(self._on_hex_edited)
        lay.addWidget(self._hex_input)
        lay.addStretch()

        scroll.setWidget(page)
        return scroll

    def _toggle_ptt(self):
        self._ptt_on = not self._ptt_on
        self._style_ptt_btn()

    def _style_ptt_btn(self):
        if self._ptt_on:
            self._ptt_btn.setText("ON")
            self._ptt_btn.setStyleSheet(f"""
                QPushButton {{ background: #001a08; color: {C.GREEN};
                    border: 1px solid {C.GREEN_D}; border-radius: 3px; }}
            """)
        else:
            self._ptt_btn.setText("OFF")
            self._ptt_btn.setStyleSheet(f"""
                QPushButton {{ background: transparent; color: {C.TEXT_DIM};
                    border: 1px solid {C.BORDER}; border-radius: 3px; }}
            """)

    def _switch_tab(self, key):
        idx_map = {
            "appearance": 0,
            "system":     1,
            "plugins":    2,
            "memory":     3,
            "audio":      4,
            "plugin_cfg": 5,
        }
        self._stack.setCurrentIndex(idx_map.get(key, 0))
        for k, b in self._tabs.items():
            on = (k == key)
            b.setStyleSheet(
                f"QPushButton {{ background: {C.PRI_GHO}; color: {C.PRI}; "
                f"border: 1px solid {C.PRI}; border-radius: 3px; }}"
                if on else
                f"QPushButton {{ background: transparent; color: {C.TEXT_MED}; "
                f"border: 1px solid {C.BORDER}; border-radius: 3px; }}"
            )

    def _pick_voice(self, name):
        self._sel_voice = name
        self._refresh_voice_btns()

    def _refresh_voice_btns(self):
        for n, b in self._voice_btns.items():
            on = (n == self._sel_voice)
            b.setChecked(on)
            b.setStyleSheet(
                f"QPushButton {{ background: {C.PRI_GHO}; color: {C.PRI}; "
                f"border: 1px solid {C.PRI}; border-radius: 3px; }}"
                if on else
                f"QPushButton {{ background: transparent; color: {C.TEXT_MED}; "
                f"border: 1px solid {C.BORDER}; border-radius: 3px; }}"
            )

    def _set_color(self, hx, update_wheel=True, preview=True):
        self._sel_color = hx.strip().lower()
        self._hex_input.blockSignals(True)
        self._hex_input.setText(self._sel_color)
        self._hex_input.blockSignals(False)
        if update_wheel:
            self._wheel.set_color(self._sel_color)
        if preview and self.on_preview:
            self.on_preview(self._sel_color)

    def _on_wheel_pick(self, hx):
        self._sel_color = hx
        self._hex_input.blockSignals(True)
        self._hex_input.setText(hx)
        self._hex_input.blockSignals(False)

    def _on_wheel_commit(self, hx):
        self._set_color(hx, update_wheel=False)

    def _on_hex_edited(self, text):
        t = text.strip().lower()
        if t.startswith("#") and len(t) == 7:
            try:
                int(t[1:], 16)
            except ValueError:
                return
            self._set_color(t, update_wheel=True, preview=True)

    def _cancel(self):
        if self.on_preview and self._sel_color != self._initial_color:
            self.on_preview(self._initial_color)
        self.hide()

    def _save(self):
        name = self._name_input.text().strip() or "XERO"
        user = self._user_input.text().strip()
        wake = self._wake_input.text().strip() or "Hey XERO"
        ptt = bool(self._ptt_on)
        self._audio_panel.apply()
        self._plugin_cfg_panel.save_all()
        self.saved.emit(name, user,
                        self._sel_color or DEFAULT_UI_COLOR,
                        self._sel_voice or "",
                        wake, ptt)
        self.hide()
