"""QSS stylesheets for RemoteDesk Manager UI — Command Center dark theme."""

# ── Colour tokens ──────────────────────────────────────────────────
_BG_DEEP = "#0d0d1a"       # deepest background
_BG_BASE = "#141428"       # main window / scroll area
_BG_SURFACE = "#1c1c36"    # cards, toolbar, menus
_BG_RAISED = "#24244a"     # inputs, elevated surfaces
_BG_HOVER = "#2e2e5c"      # hover states

_BORDER_SUBTLE = "#2a2a50"
_BORDER_DEFAULT = "#363670"
_BORDER_FOCUS = "#00d4ff"

_TEXT_PRIMARY = "#e4e4f0"
_TEXT_SECONDARY = "#9494b8"
_TEXT_MUTED = "#6a6a8e"
_TEXT_ACCENT = "#00d4ff"

_ACCENT = "#00d4ff"         # electric cyan
_ACCENT_DIM = "#0099b8"
_ACCENT_DEEP = "#006680"
_ACCENT_GLOW = "rgba(0, 212, 255, 0.15)"

_WIN_COLOR = "#4fc3f7"      # windows — sky blue
_LNX_COLOR = "#69f0ae"      # linux — neon green
_MAC_COLOR = "#b388ff"      # macos — lavender

_DANGER = "#ff5252"
_DANGER_DIM = "#cc4040"
_DANGER_BG = "rgba(255, 82, 82, 0.08)"
_DANGER_BG_HOVER = "rgba(255, 82, 82, 0.18)"

_SUCCESS = "#69f0ae"

# ── Main window, menus, toolbar, status bar, scrollbars ────────────
MAIN_STYLE: str = f"""
QMainWindow {{
    background-color: {_BG_BASE};
}}

QMenuBar {{
    background-color: {_BG_SURFACE};
    border-bottom: 1px solid {_BORDER_SUBTLE};
    padding: 4px 8px;
    font-size: 13px;
    color: {_TEXT_SECONDARY};
}}

QMenuBar::item {{
    padding: 4px 10px;
    border-radius: 4px;
}}

QMenuBar::item:selected {{
    background-color: {_BG_HOVER};
    color: {_TEXT_PRIMARY};
}}

QMenu {{
    background-color: {_BG_SURFACE};
    border: 1px solid {_BORDER_DEFAULT};
    border-radius: 6px;
    padding: 6px;
    color: {_TEXT_PRIMARY};
}}

QMenu::item {{
    padding: 6px 24px 6px 12px;
    border-radius: 4px;
}}

QMenu::item:selected {{
    background-color: {_BG_HOVER};
    color: {_ACCENT};
}}

QMenu::separator {{
    height: 1px;
    background-color: {_BORDER_SUBTLE};
    margin: 4px 8px;
}}

QToolBar {{
    background-color: {_BG_SURFACE};
    border-bottom: 1px solid {_BORDER_SUBTLE};
    padding: 8px 16px;
    spacing: 12px;
}}

QToolBar::separator {{
    width: 1px;
    background-color: {_BORDER_SUBTLE};
    margin: 4px 6px;
}}

QStatusBar {{
    background-color: {_BG_DEEP};
    border-top: 1px solid {_BORDER_SUBTLE};
    font-size: 12px;
    color: {_TEXT_MUTED};
    padding: 4px 12px;
}}

QScrollArea {{
    border: none;
    background-color: {_BG_BASE};
}}

QScrollArea > QWidget > QWidget {{
    background-color: {_BG_BASE};
}}

QScrollBar:vertical {{
    background: {_BG_BASE};
    width: 8px;
    border-radius: 4px;
    margin: 2px;
}}

QScrollBar::handle:vertical {{
    background: {_BORDER_DEFAULT};
    border-radius: 4px;
    min-height: 40px;
}}

QScrollBar::handle:vertical:hover {{
    background: {_ACCENT_DIM};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}

QScrollBar:horizontal {{
    background: {_BG_BASE};
    height: 8px;
    border-radius: 4px;
    margin: 2px;
}}

QScrollBar::handle:horizontal {{
    background: {_BORDER_DEFAULT};
    border-radius: 4px;
    min-width: 40px;
}}

QScrollBar::handle:horizontal:hover {{
    background: {_ACCENT_DIM};
}}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0px;
}}

QToolTip {{
    background-color: {_BG_RAISED};
    color: {_TEXT_PRIMARY};
    border: 1px solid {_BORDER_DEFAULT};
    border-radius: 4px;
    padding: 6px 10px;
    font-size: 12px;
}}
"""

# ── System cards ───────────────────────────────────────────────────
CARD_STYLE: str = f"""
QFrame[systemType="windows"] {{
    background-color: {_BG_SURFACE};
    border: 1px solid {_BORDER_SUBTLE};
    border-left: 4px solid {_WIN_COLOR};
    border-radius: 10px;
    padding: 0px;
}}

QFrame[systemType="windows"]:hover {{
    border: 1px solid {_WIN_COLOR};
    border-left: 4px solid {_WIN_COLOR};
    background-color: {_BG_RAISED};
}}

QFrame[systemType="linux"] {{
    background-color: {_BG_SURFACE};
    border: 1px solid {_BORDER_SUBTLE};
    border-left: 4px solid {_LNX_COLOR};
    border-radius: 10px;
    padding: 0px;
}}

QFrame[systemType="linux"]:hover {{
    border: 1px solid {_LNX_COLOR};
    border-left: 4px solid {_LNX_COLOR};
    background-color: {_BG_RAISED};
}}

QFrame[systemType="macos"] {{
    background-color: {_BG_SURFACE};
    border: 1px solid {_BORDER_SUBTLE};
    border-left: 4px solid {_MAC_COLOR};
    border-radius: 10px;
    padding: 0px;
}}

QFrame[systemType="macos"]:hover {{
    border: 1px solid {_MAC_COLOR};
    border-left: 4px solid {_MAC_COLOR};
    background-color: {_BG_RAISED};
}}
"""

# ── Buttons ────────────────────────────────────────────────────────
BUTTON_STYLE: str = f"""
QPushButton {{
    background-color: {_BG_RAISED};
    border: 1px solid {_BORDER_DEFAULT};
    border-radius: 6px;
    padding: 7px 16px;
    font-size: 13px;
    color: {_TEXT_SECONDARY};
    font-weight: 500;
}}

QPushButton:hover {{
    background-color: {_BG_HOVER};
    border-color: {_TEXT_MUTED};
    color: {_TEXT_PRIMARY};
}}

QPushButton:pressed {{
    background-color: {_BORDER_DEFAULT};
}}

QPushButton#connectButton {{
    background-color: {_ACCENT_DEEP};
    color: {_TEXT_PRIMARY};
    border: 1px solid {_ACCENT_DIM};
    font-weight: bold;
    padding: 8px 22px;
    font-size: 13px;
    letter-spacing: 0.5px;
}}

QPushButton#connectButton:hover {{
    background-color: {_ACCENT_DIM};
    border-color: {_ACCENT};
}}

QPushButton#connectButton:pressed {{
    background-color: {_ACCENT};
    color: {_BG_DEEP};
}}

QPushButton#deleteButton {{
    background-color: transparent;
    color: {_DANGER};
    border: 1px solid {_DANGER_DIM};
}}

QPushButton#deleteButton:hover {{
    background-color: {_DANGER_BG_HOVER};
    border-color: {_DANGER};
}}

QPushButton#deleteButton:pressed {{
    background-color: {_DANGER};
    color: #ffffff;
}}

QPushButton#addButton {{
    background-color: {_ACCENT_DEEP};
    color: {_TEXT_PRIMARY};
    border: 1px solid {_ACCENT_DIM};
    font-weight: bold;
    font-size: 14px;
    padding: 6px 20px;
    border-radius: 6px;
    letter-spacing: 0.3px;
}}

QPushButton#addButton:hover {{
    background-color: {_ACCENT_DIM};
    border-color: {_ACCENT};
}}

QPushButton#addButton:pressed {{
    background-color: {_ACCENT};
    color: {_BG_DEEP};
}}
"""

# ── Search bar ─────────────────────────────────────────────────────
SEARCH_BAR_STYLE: str = f"""
QLineEdit#searchBar {{
    background-color: {_BG_RAISED};
    border: 1px solid {_BORDER_SUBTLE};
    border-radius: 8px;
    padding: 8px 14px;
    font-size: 13px;
    color: {_TEXT_PRIMARY};
    min-width: 280px;
    selection-background-color: {_ACCENT_DEEP};
}}

QLineEdit#searchBar:focus {{
    border-color: {_ACCENT};
    background-color: {_BG_HOVER};
}}

QLineEdit#searchBar::placeholder {{
    color: {_TEXT_MUTED};
}}
"""

# ── Dialog styling ─────────────────────────────────────────────────
DIALOG_STYLE: str = f"""
QDialog {{
    background-color: {_BG_BASE};
    color: {_TEXT_PRIMARY};
}}

QLabel {{
    color: {_TEXT_PRIMARY};
    font-size: 13px;
}}

QLineEdit, QTextEdit {{
    background-color: {_BG_RAISED};
    border: 1px solid {_BORDER_SUBTLE};
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 13px;
    color: {_TEXT_PRIMARY};
    selection-background-color: {_ACCENT_DEEP};
}}

QLineEdit:focus, QTextEdit:focus {{
    border-color: {_ACCENT};
}}

QLineEdit::placeholder {{
    color: {_TEXT_MUTED};
}}

QComboBox {{
    background-color: {_BG_RAISED};
    border: 1px solid {_BORDER_SUBTLE};
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 13px;
    color: {_TEXT_PRIMARY};
    min-height: 20px;
}}

QComboBox:hover {{
    border-color: {_TEXT_MUTED};
}}

QComboBox:focus {{
    border-color: {_ACCENT};
}}

QComboBox::drop-down {{
    border: none;
    width: 28px;
}}

QComboBox::down-arrow {{
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 6px solid {_TEXT_MUTED};
    margin-right: 8px;
}}

QComboBox QAbstractItemView {{
    background-color: {_BG_SURFACE};
    border: 1px solid {_BORDER_DEFAULT};
    border-radius: 4px;
    color: {_TEXT_PRIMARY};
    selection-background-color: {_BG_HOVER};
    selection-color: {_ACCENT};
    outline: none;
    padding: 4px;
}}

QSpinBox {{
    background-color: {_BG_RAISED};
    border: 1px solid {_BORDER_SUBTLE};
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 13px;
    color: {_TEXT_PRIMARY};
    min-height: 20px;
}}

QSpinBox:focus {{
    border-color: {_ACCENT};
}}

QSpinBox::up-button, QSpinBox::down-button {{
    background-color: {_BG_HOVER};
    border: none;
    width: 20px;
    border-radius: 3px;
}}

QSpinBox::up-button:hover, QSpinBox::down-button:hover {{
    background-color: {_BORDER_DEFAULT};
}}

QSpinBox::up-arrow {{
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-bottom: 5px solid {_TEXT_SECONDARY};
}}

QSpinBox::down-arrow {{
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid {_TEXT_SECONDARY};
}}

QCheckBox {{
    color: {_TEXT_PRIMARY};
    font-size: 13px;
    spacing: 8px;
}}

QCheckBox::indicator {{
    width: 18px;
    height: 18px;
    border: 2px solid {_BORDER_DEFAULT};
    border-radius: 4px;
    background-color: {_BG_RAISED};
}}

QCheckBox::indicator:hover {{
    border-color: {_ACCENT_DIM};
}}

QCheckBox::indicator:checked {{
    background-color: {_ACCENT_DEEP};
    border-color: {_ACCENT};
}}

QGroupBox {{
    color: {_TEXT_SECONDARY};
    font-size: 13px;
    font-weight: bold;
    border: 1px solid {_BORDER_SUBTLE};
    border-radius: 8px;
    margin-top: 16px;
    padding: 20px 12px 12px 12px;
    background-color: {_BG_SURFACE};
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 2px 12px;
    left: 12px;
    color: {_ACCENT};
}}

QDialogButtonBox QPushButton {{
    background-color: {_BG_RAISED};
    border: 1px solid {_BORDER_DEFAULT};
    border-radius: 6px;
    padding: 8px 24px;
    font-size: 13px;
    color: {_TEXT_SECONDARY};
    min-width: 80px;
    font-weight: 500;
}}

QDialogButtonBox QPushButton:hover {{
    background-color: {_BG_HOVER};
    color: {_TEXT_PRIMARY};
    border-color: {_TEXT_MUTED};
}}

QDialogButtonBox QPushButton:default {{
    background-color: {_ACCENT_DEEP};
    color: {_TEXT_PRIMARY};
    border: 1px solid {_ACCENT_DIM};
    font-weight: bold;
}}

QDialogButtonBox QPushButton:default:hover {{
    background-color: {_ACCENT_DIM};
    border-color: {_ACCENT};
}}

QMessageBox {{
    background-color: {_BG_BASE};
}}

QMessageBox QLabel {{
    color: {_TEXT_PRIMARY};
    font-size: 13px;
}}
"""

# ── Type badge colour definitions ─────────────────────────────────
TYPE_BADGE_COLORS: dict[str, dict[str, str]] = {
    "windows": {"bg": _WIN_COLOR, "fg": "#0d0d1a", "label": "\u229e WIN", "glow": _WIN_COLOR},
    "linux":   {"bg": _LNX_COLOR, "fg": "#0d0d1a", "label": "\u2318 LNX", "glow": _LNX_COLOR},
    "macos":   {"bg": _MAC_COLOR, "fg": "#0d0d1a", "label": "\u2318 MAC", "glow": _MAC_COLOR},
}

# ── Colour tokens exported for programmatic use ───────────────────
COLORS = {
    "bg_deep": _BG_DEEP,
    "bg_base": _BG_BASE,
    "bg_surface": _BG_SURFACE,
    "bg_raised": _BG_RAISED,
    "bg_hover": _BG_HOVER,
    "border_subtle": _BORDER_SUBTLE,
    "border_default": _BORDER_DEFAULT,
    "border_focus": _BORDER_FOCUS,
    "text_primary": _TEXT_PRIMARY,
    "text_secondary": _TEXT_SECONDARY,
    "text_muted": _TEXT_MUTED,
    "text_accent": _TEXT_ACCENT,
    "accent": _ACCENT,
    "accent_dim": _ACCENT_DIM,
    "accent_deep": _ACCENT_DEEP,
    "danger": _DANGER,
    "success": _SUCCESS,
    "win_color": _WIN_COLOR,
    "lnx_color": _LNX_COLOR,
    "mac_color": _MAC_COLOR,
}
