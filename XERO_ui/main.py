"""XERO Demo.
Sidebar bottom: PUSH TO TALK + HOLD SPACE hint + AI CORE ACTIVE.
Settings: APPEARANCE / SYSTEM / PLUGINS / MEMORY / AUDIO / PLUGIN CONFIG.
Special comments marked with # === CUSTOMIZE HERE === allow easy editing.
"""

import json
import math
import platform
import sys
import time
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QShortcut, QKeySequence
from PyQt6.QtWidgets import (
    QApplication, QFrame, QHBoxLayout, QLabel, QLineEdit, QMainWindow,
    QPushButton, QVBoxLayout, QWidget,
)

from ui import (
    HudCanvas, MetricBar, LogWidget, NewsPanel, SettingsDialog,
    C, qcol, apply_ui_accent, current_palette, current_theme_mode,
    set_theme_mode, DEFAULT_UI_COLOR, retheme_all_widgets,
)

# === CUSTOMIZE HERE: state file name (changed to stop old JARVIS state loading) ===
STATE_FILE = Path(__file__).parent / "xero_state.json"


# ═════════════════════════════════════════════════════════════════════════════
# === CUSTOMIZE HERE: VOICE LIST ===
# ═════════════════════════════════════════════════════════════════════════════

DEMO_VOICES = ["Puck", "Charon", "Kore", "Fenrir", "Aoede", "Leda", "Orus", "Zephyr"]


# ═════════════════════════════════════════════════════════════════════════════
# === CUSTOMIZE HERE: DEMO PLUGINS ===
# ═════════════════════════════════════════════════════════════════════════════

DEMO_PLUGINS = [
    {"name": "3D Printer", "description": "Moonraker/Klipper", "file": "printer.py", "valid": True, "error": "", "enabled": True},
    {"name": "Home Automation", "description": "MQTT lights", "file": "home_auto.py", "valid": True, "error": "", "enabled": True},
    {"name": "Calendar Sync", "description": "Google Calendar", "file": "calendar.py", "valid": True, "error": "", "enabled": True},
    {"name": "Broken Plugin", "description": "", "file": "broken.py", "valid": False, "error": "ImportError", "enabled": False},
]


# ═════════════════════════════════════════════════════════════════════════════
# === CUSTOMIZE HERE: DEMO MEMORY ===
# ═════════════════════════════════════════════════════════════════════════════

DEMO_MEMORY = [
    {"key": "user_name", "value": "Tony", "category": "identity", "updated": "2026-12-18"},
    {"key": "timezone", "value": "Asia/Karachi", "category": "preferences", "updated": "2026-12-15"},
    {"key": "favourite_os", "value": "Windows 11", "category": "preferences", "updated": "2026-12-10"},
]


# ═════════════════════════════════════════════════════════════════════════════
# === CUSTOMIZE HERE: PLUGIN CONFIG SECTIONS ===
# ═════════════════════════════════════════════════════════════════════════════

DEMO_PLUGIN_SECTIONS = [
    {
        "namespace": "printer",
        "title": "3D Printer",
        "description": "Moonraker/Klipper connection.",
        "fields": [
            {"key": "host", "type": "text", "label": "Host", "default": "192.168.1.50"},
            {"key": "port", "type": "int", "label": "Port", "default": 7125},
            {"key": "autoconnect", "type": "bool", "label": "Auto-connect", "default": True},
        ],
        "test": lambda ns, v: (True, f"Connected to {v.get('host')}:{v.get('port')}"),
    },
]


# ═════════════════════════════════════════════════════════════════════════════
# === CUSTOMIZE HERE: NEWS CONTENT ===
# ═════════════════════════════════════════════════════════════════════════════

DEMO_NEWS = (
    "Latest news: top world news today\n\n"
    "1. Global markets rally as central banks signal steady rates [Reuters]\n"
    "   Markets closed higher across major indices on Wednesday.\n\n"
    "2. New AI breakthroughs announced in healthcare diagnostics [BBC]\n"
    "   Researchers demonstrate early detection capabilities.\n\n"
    "3. Climate summit reaches historic agreement on emissions [AP]\n"
    "   Nations commit to accelerated timelines."
)


def _probe_audio(kind: str) -> list[str]:
    try:
        import sounddevice as sd
        devs = sd.query_devices()
        if kind == "input":
            return [d["name"] for d in devs if d["max_input_channels"] > 0]
        return [d["name"] for d in devs if d["max_output_channels"] > 0]
    except Exception:
        return (["Built-in Microphone", "USB Headset"] if kind == "input"
                else ["Built-in Speakers", "USB Headset"])


class State:
    def __init__(self, path: Path):
        self.path = path
        try:
            self.data = json.loads(path.read_text())
        except Exception:
            self.data = {}
        # Migration: purani JARVIS values ko XERO mein badal do
        if str(self.data.get("name", "")).strip().upper() in ("JARVIS", "J.A.R.V.I.S"):
            self.data["name"] = "XERO"
        if "jarvis" in str(self.data.get("wake_word", "")).lower():
            self.data["wake_word"] = "Hey XERO"
        if self.data:
            self.save()

    def save(self):
        try:
            self.path.write_text(json.dumps(self.data, indent=2))
        except Exception:
            pass

    def get(self, key, default=None):
        return self.data.get(key, default)

    def set(self, key, val):
        self.data[key] = val
        self.save()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.state = State(STATE_FILE)

        saved_mode = self.state.get("theme_mode", "dark")
        saved_accent = self.state.get("color", DEFAULT_UI_COLOR)
        if saved_mode in ("dark", "light"):
            set_theme_mode(saved_mode, saved_accent)

        self.setWindowTitle("XERO")
        self.resize(1320, 780)
        self.setStyleSheet(f"QMainWindow {{ background: {C.BG}; }}")

        self._mic_active = True
        self._ptt_active = bool(self.state.get("push_to_talk", False))
        self._start_time = time.time()
        self._speaking_phase = 0.0

        root = QWidget()
        self.setCentralWidget(root)
        outer = QVBoxLayout(root)
        outer.setContentsMargins(8, 6, 8, 4)
        outer.setSpacing(6)

        outer.addWidget(self._build_header())

        body = QHBoxLayout()
        body.setSpacing(8)
        outer.addLayout(body, 1)

        body.addWidget(self._build_left_sidebar(), 0)
        body.addLayout(self._build_center_column(), 1)
        body.addLayout(self._build_right_column(), 0)

        outer.addWidget(self._build_footer())

        self._settings = SettingsDialog(
            assistant_name=self.state.get("name", "XERO"),
            user_name=self.state.get("user", ""),
            ui_color=self.state.get("color", DEFAULT_UI_COLOR),
            voice=self.state.get("voice", DEMO_VOICES[0]),
            available_voices=DEMO_VOICES,
            plugins=self._build_plugins_list(),
            memory_entries_fn=lambda: DEMO_MEMORY,
            forget_fn=self._forget_memory,
            audio_kwargs={
                "list_devices": _probe_audio,
                "get_in": lambda: self.state.get("input_device", ""),
                "get_out": lambda: self.state.get("output_device", ""),
                "save_in": lambda v: self.state.set("input_device", v),
                "save_out": lambda v: self.state.set("output_device", v),
            },
            plugin_sections=DEMO_PLUGIN_SECTIONS,
            wake_word=self.state.get("wake_word", "Hey XERO"),
            push_to_talk=self._ptt_active,
            os_name=self.state.get("os", "windows"),
            parent=self.centralWidget(),
        )
        self._settings.on_preview = self._preview_accent
        self._settings.saved.connect(self._on_settings_saved)
        self._settings.audio_changed.connect(
            lambda: self.log.append_log("sys: audio devices updated"))
        self._settings._plugins_panel._get_enabled = (
            lambda n: self.state.get("plugins", {}).get(n, True))
        self._settings._plugins_panel._set_enabled = self._set_plugin_enabled
        self._settings.hide()

        if saved_accent and saved_accent.lower() != DEFAULT_UI_COLOR.lower():
            old = current_palette()
            if apply_ui_accent(saved_accent):
                retheme_all_widgets(old, current_palette())

        QShortcut(QKeySequence("F4"), self, activated=self._toggle_mic)
        QShortcut(QKeySequence("F1"), self, activated=self._toggle_fullscreen)
        QShortcut(QKeySequence("Escape"), self, activated=self._interrupt)

        self._clock_tmr = QTimer(self)
        self._clock_tmr.timeout.connect(self._update_clock)
        self._clock_tmr.start(1000)
        self._update_clock()

        self._t = 0.0
        self._tmr = QTimer(self)
        self._tmr.timeout.connect(self._tick)
        self._tmr.start(500)

        self.news.set_news(DEMO_NEWS)
        self.log.append_log("SYS: XERO online.")
        self.log.append_log(
            "XERO: Assalam-o-Alaikum sir. How can i help you?")

        self._update_theme_btn_icon()
        self._style_sidebar_ptt()

    # ── TOP HEADER ─────────────────────────────────────────────────────────
    def _build_header(self) -> QWidget:
        bar = QFrame()
        bar.setFixedHeight(64)
        bar.setStyleSheet(f"""
            QFrame {{
                background: {C.PANEL};
                border-bottom: 1px solid {C.BORDER_A};
            }}
        """)
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(10, 4, 10, 4)
        lay.setSpacing(10)

        left_btns = QHBoxLayout()
        left_btns.setSpacing(6)

        self.theme_btn = QPushButton("☀")
        self.theme_btn.setFixedSize(32, 28)
        self.theme_btn.setFont(QFont("Segoe UI Symbol", 13))
        self.theme_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.theme_btn.setToolTip("Toggle Light / Dark Mode")
        self.theme_btn.setStyleSheet(self._small_icon_btn_css())
        self.theme_btn.clicked.connect(self._toggle_theme)
        left_btns.addWidget(self.theme_btn)

        self.gear_btn = QPushButton("⚙")
        self.gear_btn.setFixedSize(32, 28)
        self.gear_btn.setFont(QFont("Segoe UI Symbol", 14))
        self.gear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.gear_btn.setToolTip("Settings")
        self.gear_btn.setStyleSheet(self._small_icon_btn_css())
        self.gear_btn.clicked.connect(self.open_settings)
        left_btns.addWidget(self.gear_btn)

        left_w = QWidget()
        left_w.setStyleSheet("background: transparent; border: none;")
        left_w.setLayout(left_btns)
        lay.addWidget(left_w, 0, Qt.AlignmentFlag.AlignVCenter)

        lay.addStretch(1)

        mid_box = QVBoxLayout()
        mid_box.setSpacing(0)
        mid_box.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_lbl = QLabel("XERO")
        self.title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_lbl.setFont(QFont("Courier New", 18, QFont.Weight.Bold))
        self.title_lbl.setStyleSheet(
            f"color: {C.PRI}; background: transparent; border: none;")
        mid_box.addWidget(self.title_lbl)

        sub = QLabel("A Friendly Assistant")
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub.setFont(QFont("Courier New", 7))
        sub.setStyleSheet(
            f"color: {C.TEXT_DIM}; background: transparent; border: none;")
        mid_box.addWidget(sub)

        mid_w = QWidget()
        mid_w.setStyleSheet("background: transparent; border: none;")
        mid_w.setLayout(mid_box)
        lay.addWidget(mid_w, 0, Qt.AlignmentFlag.AlignVCenter)

        lay.addStretch(1)

        right_box = QVBoxLayout()
        right_box.setSpacing(0)
        right_box.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        self.time_lbl = QLabel("00:00:00")
        self.time_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.time_lbl.setFont(QFont("Courier New", 16, QFont.Weight.Bold))
        self.time_lbl.setStyleSheet(
            f"color: {C.PRI}; background: transparent; border: none;")
        right_box.addWidget(self.time_lbl)

        self.date_lbl = QLabel("")
        self.date_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.date_lbl.setFont(QFont("Courier New", 7))
        self.date_lbl.setStyleSheet(
            f"color: {C.TEXT_DIM}; background: transparent; border: none;")
        right_box.addWidget(self.date_lbl)

        right_w = QWidget()
        right_w.setStyleSheet("background: transparent; border: none;")
        right_w.setLayout(right_box)
        lay.addWidget(right_w, 0, Qt.AlignmentFlag.AlignVCenter)

        return bar

    def _small_icon_btn_css(self) -> str:
        return f"""
            QPushButton {{
                background: {C.PANEL2};
                color: {C.PRI};
                border: 1px solid {C.BORDER_B};
                border-radius: 3px;
            }}
            QPushButton:hover {{
                background: {C.PRI_GHO};
                border-color: {C.PRI};
            }}
        """

    # ── LEFT SIDEBAR ───────────────────────────────────────────────────────
    def _build_left_sidebar(self) -> QWidget:
        side = QFrame()
        side.setFixedWidth(158)
        side.setStyleSheet(f"""
            QFrame {{
                background: {C.PANEL};
                border: 1px solid {C.BORDER};
                border-radius: 4px;
            }}
        """)
        lay = QVBoxLayout(side)
        lay.setContentsMargins(6, 8, 6, 8)
        lay.setSpacing(6)

        hdr = QLabel("▸ SYS MONITOR")
        hdr.setFont(QFont("Courier New", 8, QFont.Weight.Bold))
        hdr.setStyleSheet(f"color: {C.PRI}; background: transparent; border: none;")
        lay.addWidget(hdr)

        self.cpu_bar = MetricBar("CPU", C.PRI)
        self.mem_bar = MetricBar("MEM", C.ACC2)
        self.net_bar = MetricBar("NET", C.GREEN)
        self.gpu_bar = MetricBar("GPU", C.PRI)
        self.tmp_bar = MetricBar("TMP", C.ACC)
        for b in (self.cpu_bar, self.mem_bar, self.net_bar, self.gpu_bar, self.tmp_bar):
            lay.addWidget(b)

        info_box = QFrame()
        info_box.setStyleSheet(f"""
            QFrame {{
                background: {C.PANEL2};
                border: 1px solid {C.BORDER_A};
                border-radius: 4px;
            }}
        """)
        ib = QVBoxLayout(info_box)
        ib.setContentsMargins(8, 6, 8, 6)
        ib.setSpacing(2)
        self.up_lbl = QLabel("UP  00:00")
        self.up_lbl.setFont(QFont("Courier New", 8, QFont.Weight.Bold))
        self.up_lbl.setStyleSheet(f"color: {C.GREEN}; background: transparent; border: none;")
        ib.addWidget(self.up_lbl)
        proc_lbl = QLabel("PROC  169")
        proc_lbl.setFont(QFont("Courier New", 8))
        proc_lbl.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
        ib.addWidget(proc_lbl)
        os_name = {"Windows": "WIN", "Darwin": "MAC", "Linux": "LIN"}.get(
            platform.system(), "WIN")
        os_lbl = QLabel(f"OS  {os_name}")
        os_lbl.setFont(QFont("Courier New", 8))
        os_lbl.setStyleSheet(f"color: {C.ACC2}; background: transparent; border: none;")
        ib.addWidget(os_lbl)
        lay.addWidget(info_box)

        lay.addStretch(1)

        self.sidebar_ptt_btn = QPushButton("PUSH TO TALK")
        self.sidebar_ptt_btn.setFixedHeight(38)
        self.sidebar_ptt_btn.setFont(QFont("Courier New", 8, QFont.Weight.Bold))
        self.sidebar_ptt_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.sidebar_ptt_btn.setToolTip("Push-to-Talk mode — hold SPACE to speak")
        self.sidebar_ptt_btn.clicked.connect(self._toggle_sidebar_ptt)
        lay.addWidget(self.sidebar_ptt_btn)

        self.hold_space_lbl = QLabel("HOLD  SPACE")
        self.hold_space_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.hold_space_lbl.setFont(QFont("Courier New", 7, QFont.Weight.Bold))
        self.hold_space_lbl.setStyleSheet(
            f"color: {C.GREEN}; background: transparent; border: none;")
        self.hold_space_lbl.setVisible(False)
        lay.addWidget(self.hold_space_lbl)

        ai_core = QLabel("AI CORE\nACTIVE")
        ai_core.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ai_core.setFixedHeight(40)
        ai_core.setFont(QFont("Courier New", 7, QFont.Weight.Bold))
        ai_core.setStyleSheet(f"""
            QLabel {{
                background: {C.PANEL2};
                color: {C.GREEN};
                border: 1px solid {C.BORDER_B};
                border-radius: 3px;
            }}
        """)
        lay.addWidget(ai_core)

        return side

    # ── Sidebar PTT helpers ────────────────────────────────────────────────
    def _style_sidebar_ptt(self):
        if self._ptt_active:
            self.sidebar_ptt_btn.setText("PUSH TO TALK  ✓")
            self.sidebar_ptt_btn.setStyleSheet(f"""
                QPushButton {{
                    background: #001a08;
                    color: {C.GREEN};
                    border: 1px solid {C.GREEN_D};
                    border-radius: 3px;
                    font-weight: bold;
                }}
                QPushButton:hover {{
                    background: #082a15;
                    border-color: {C.GREEN};
                }}
            """)
            self.hold_space_lbl.setVisible(True)
        else:
            self.sidebar_ptt_btn.setText("PUSH TO TALK")
            self.sidebar_ptt_btn.setStyleSheet(f"""
                QPushButton {{
                    background: {C.PANEL2};
                    color: {C.TEXT_MED};
                    border: 1px solid {C.BORDER};
                    border-radius: 3px;
                    font-weight: bold;
                }}
                QPushButton:hover {{
                    color: {C.PRI};
                    border-color: {C.BORDER_B};
                }}
            """)
            self.hold_space_lbl.setVisible(False)

    def _toggle_sidebar_ptt(self):
        self._ptt_active = not self._ptt_active
        self._style_sidebar_ptt()
        self.state.set("push_to_talk", self._ptt_active)
        self.log.append_log(
            "SYS: Push-to-Talk " +
            ("ON — hold SPACE to speak" if self._ptt_active else "OFF"))

    # ── CENTER COLUMN  ──────────────────────────────────────────────────────
    def _build_center_column(self) -> QVBoxLayout:
        col = QVBoxLayout()
        col.setSpacing(8)

        hud_frame = QFrame()
        hud_frame.setStyleSheet(f"""
            QFrame {{
                background: {C.BG};
                border: 1px solid {C.BORDER};
                border-radius: 4px;
            }}
        """)
        hl = QVBoxLayout(hud_frame)
        hl.setContentsMargins(2, 2, 2, 2)
        self.canvas = HudCanvas(self.state.get("name", "XERO"))
        hl.addWidget(self.canvas)
        col.addWidget(hud_frame, 1)

        self.news = NewsPanel()
        col.addWidget(self.news, 0)

        return col

    # ── RIGHT COLUMN ───────────────────────────────────────────────────────
    def _build_right_column(self) -> QVBoxLayout:
        col = QVBoxLayout()
        col.setSpacing(6)

        wrap = QWidget()
        wrap.setFixedWidth(360)
        wrap.setStyleSheet("background: transparent;")
        wl = QVBoxLayout(wrap)
        wl.setContentsMargins(0, 0, 0, 0)
        wl.setSpacing(6)

        hdr = QLabel("▸ ACTIVITY LOG")
        hdr.setFont(QFont("Courier New", 8, QFont.Weight.Bold))
        hdr.setStyleSheet(f"color: {C.PRI}; background: transparent; border: none;")
        wl.addWidget(hdr)

        self.log = LogWidget()
        self.log.set_assistant_name(self.state.get("name", "XERO"))
        wl.addWidget(self.log, 1)

        cmd_hdr = QLabel("▸ COMMAND INPUT")
        cmd_hdr.setFont(QFont("Courier New", 8, QFont.Weight.Bold))
        cmd_hdr.setStyleSheet(f"color: {C.PRI}; background: transparent; border: none;")
        wl.addWidget(cmd_hdr)

        cmd_row = QHBoxLayout()
        cmd_row.setSpacing(4)
        self.cmd_input = QLineEdit()
        self.cmd_input.setPlaceholderText("Type a command or question...")
        self.cmd_input.setFont(QFont("Courier New", 9))
        self.cmd_input.setFixedHeight(32)
        self.cmd_input.setStyleSheet(f"""
            QLineEdit {{
                background: {C.PANEL};
                color: {C.TEXT};
                border: 1px solid {C.BORDER};
                border-radius: 3px;
                padding: 4px 8px;
            }}
            QLineEdit:focus {{ border-color: {C.PRI}; }}
        """)
        self.cmd_input.returnPressed.connect(self._send_command)
        cmd_row.addWidget(self.cmd_input, 1)

        send_btn = QPushButton("▶")
        send_btn.setFixedSize(30, 32)
        send_btn.setFont(QFont("Courier New", 9, QFont.Weight.Bold))
        send_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        send_btn.setStyleSheet(f"""
            QPushButton {{
                background: {C.PANEL2}; color: {C.PRI};
                border: 1px solid {C.BORDER_B}; border-radius: 3px;
            }}
            QPushButton:hover {{ background: {C.PRI_GHO}; border-color: {C.PRI}; }}
        """)
        send_btn.clicked.connect(self._send_command)
        cmd_row.addWidget(send_btn)
        wl.addLayout(cmd_row)

        self.interrupt_btn = QPushButton("✋  INTERRUPT   [ESC]")
        self.interrupt_btn.setFixedHeight(44)
        self.interrupt_btn.setFont(QFont("Courier New", 10, QFont.Weight.Bold))
        self.interrupt_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.interrupt_btn.setStyleSheet(f"""
            QPushButton {{
                background: #1a0508;
                color: #ff4455;
                border: 1px solid #cc2233;
                border-radius: 4px;
            }}
            QPushButton:hover {{
                background: #2a080d;
                border-color: {C.RED};
                color: #ff6677;
            }}
        """)
        self.interrupt_btn.clicked.connect(self._interrupt)
        wl.addWidget(self.interrupt_btn)

        self.mic_btn = QPushButton("🎙  MICROPHONE ACTIVE")
        self.mic_btn.setFixedHeight(44)
        self.mic_btn.setFont(QFont("Courier New", 10, QFont.Weight.Bold))
        self.mic_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.mic_btn.clicked.connect(self._toggle_mic)
        self._style_mic_btn()
        wl.addWidget(self.mic_btn)

        col.addWidget(wrap)
        return col

    def _style_mic_btn(self):
        if self._mic_active:
            self.mic_btn.setText("🎙  MICROPHONE ACTIVE")
            self.mic_btn.setStyleSheet(f"""
                QPushButton {{
                    background: #041a0d;
                    color: {C.GREEN};
                    border: 1px solid {C.GREEN_D};
                    border-radius: 4px;
                }}
                QPushButton:hover {{
                    background: #082a15;
                    border-color: {C.GREEN};
                }}
            """)
        else:
            self.mic_btn.setText("🔇  MICROPHONE MUTED")
            self.mic_btn.setStyleSheet(f"""
                QPushButton {{
                    background: #1a0810;
                    color: {C.MUTED_C};
                    border: 1px solid #882244;
                    border-radius: 4px;
                }}
                QPushButton:hover {{
                    background: #2a0c18;
                    border-color: {C.RED};
                }}
            """)

    # ── FOOTER ─────────────────────────────────────────────────────────────
    def _build_footer(self) -> QWidget:
        bar = QFrame()
        bar.setFixedHeight(22)
        bar.setStyleSheet(f"QFrame {{ background: {C.PANEL}; border: none; }}")
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(8, 0, 8, 0)

        left = QLabel("[F4] Mute   ·   [F1] Fullscreen")
        left.setFont(QFont("Courier New", 7))
        left.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent;")
        lay.addWidget(left)
        lay.addStretch()

        # === CUSTOMIZE HERE: FOOTER RIGHT TEXT ===
        right = QLabel("FYP")
        right.setFont(QFont("Courier New", 7))
        right.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent;")
        lay.addWidget(right)
        return bar

    # ── THEME TOGGLE ───────────────────────────────────────────────────────
    def _toggle_theme(self):
        target = "light" if current_theme_mode() == "dark" else "dark"
        accent = self.state.get("color", DEFAULT_UI_COLOR)
        set_theme_mode(target, accent)
        self.state.set("theme_mode", target)
        self._update_theme_btn_icon()
        self._style_mic_btn()
        self._style_sidebar_ptt()
        for w in self.findChildren(QWidget):
            w.update()
        self.update()

    def _update_theme_btn_icon(self):
        if current_theme_mode() == "light":
            self.theme_btn.setText("🌙")
            self.theme_btn.setToolTip("Switch to Dark Mode")
        else:
            self.theme_btn.setText("☀")
            self.theme_btn.setToolTip("Switch to Light Mode")

    # ── ACTIONS ────────────────────────────────────────────────────────────
    def open_settings(self):
        self._settings._ptt_on = self._ptt_active
        self._settings._style_ptt_btn()
        p = self.centralWidget()
        self._settings.move(
            max(0, (p.width() - self._settings.width()) // 2),
            max(0, (p.height() - self._settings.height()) // 2),
        )
        self._settings.show()
        self._settings.raise_()

    def _preview_accent(self, hex_str):
        old = current_palette()
        if apply_ui_accent(hex_str):
            retheme_all_widgets(old, current_palette())

    def _on_settings_saved(self, name, user, color, voice, wake_word, push_to_talk):
        # Force name to XERO if somehow blank or old JARVIS
        if not name or name.strip().upper() in ("JARVIS", "J.A.R.V.I.S"):
            name = "XERO"
        self.state.set("name", name)
        self.state.set("user", user)
        self.state.set("color", color)
        self.state.set("voice", voice)
        self.state.set("wake_word", wake_word)
        self.state.set("push_to_talk", push_to_talk)
        self.canvas.set_assistant_name(name)
        self.log.set_assistant_name(name)
        self.title_lbl.setText(name.upper())
        self._preview_accent(color)

        self._ptt_active = push_to_talk
        self._style_sidebar_ptt()

        if hasattr(self._settings, "_system_panel"):
            self.state.set("os", self._settings._system_panel.selected())

        self.log.append_log(
            f"SYS: Settings applied — name={name}, voice={voice}, "
            f"wake='{wake_word}', PTT={'ON' if push_to_talk else 'OFF'}")

    def _build_plugins_list(self):
        ps = self.state.get("plugins", {})
        return [{**p, "enabled": ps.get(p["name"], p.get("enabled", True))}
                for p in DEMO_PLUGINS]

    def _set_plugin_enabled(self, name, val):
        p = dict(self.state.get("plugins", {}))
        p[name] = val
        self.state.set("plugins", p)

    def _forget_memory(self, key, cat):
        self.log.append_log(f"SYS: Forgot '{key}' ({cat})")

    def _send_command(self):
        txt = self.cmd_input.text().strip()
        if not txt:
            return
        self.cmd_input.clear()
        self.log.append_log(f"YOU: {txt}")
        self.canvas.set_state("THINKING")
        QTimer.singleShot(1200, lambda: self._reply(txt))

    def _reply(self, txt):
        self.canvas.set_state("SPEAKING")
        self.canvas.set_speaking(True)
        self.log.append_log(f"XERO: Processing: {txt}")
        QTimer.singleShot(2500, lambda: (
            self.canvas.set_speaking(False),
            self.canvas.set_state("LISTENING"),
        ))

    def _interrupt(self):
        self.canvas.set_speaking(False)
        self.canvas.set_state("LISTENING")
        self.canvas.set_audio_level(0.0)
        self.log.append_log("SYS: ⚡ Interrupted by user.")

    def _toggle_mic(self):
        self._mic_active = not self._mic_active
        self.canvas.set_muted(not self._mic_active)
        self._style_mic_btn()
        self.log.append_log(
            "SYS: Microphone " + ("ACTIVE" if self._mic_active else "MUTED"))

    def _toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def _update_clock(self):
        now = time.localtime()
        self.time_lbl.setText(time.strftime("%H:%M:%S", now))
        self.date_lbl.setText(time.strftime("%a %d %b %Y", now))
        elapsed = int(time.time() - self._start_time)
        m, s = divmod(elapsed, 60)
        h, m = divmod(m, 60)
        self.up_lbl.setText(f"UP  {h:02d}:{m:02d}")

    def _tick(self):
        self._t += 0.5
        cpu = 4 + 18 * abs(math.sin(self._t * 0.6))
        mem = 56 + 6 * math.cos(self._t * 0.3)
        net_pct = 35 + 25 * math.sin(self._t * 1.4)
        net_kb = int(100 + 40 * abs(math.sin(self._t * 1.4)))

        self.cpu_bar.set_value(cpu, f"{int(cpu)}%")
        self.mem_bar.set_value(mem, f"{int(mem)}%")
        self.net_bar.set_value(net_pct, f"{net_kb}KB/s")
        self.gpu_bar.set_value(0, "N/A")
        self.tmp_bar.set_value(0, "N/A")

        if not self.canvas.speaking:
            speaking = self._mic_active and ((int(self._t) % 8) in (2, 3, 4))
            if speaking:
                self.canvas.set_state("SPEAKING")
                self.canvas.set_speaking(True)
                self.canvas.set_audio_level(0.4 + 0.3 * abs(math.sin(self._t * 3)))
            else:
                self.canvas.set_state("LISTENING" if self._mic_active else "MUTED")
                self.canvas.set_speaking(False)
        else:
            self.canvas.set_audio_level(0.4 + 0.3 * abs(math.sin(self._t * 3)))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec())