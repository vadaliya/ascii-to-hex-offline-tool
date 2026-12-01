"""
PySide6 UI Components for ASCII to Hex Offline Tool.
Includes PanelWidget, SettingsDrawer, SwitchToggle, and QSS stylesheet generators with clear, legible typography,
screen-resolution responsive font scaling, and light/dark theme support.
"""

from PySide6.QtCore import Qt, Signal, QSize, QTimer
from PySide6.QtGui import QFont, QCursor, QColor
from PySide6.QtWidgets import (
    QWidget, QFrame, QVBoxLayout, QHBoxLayout, QLabel,
    QPlainTextEdit, QPushButton, QComboBox, QCheckBox,
    QSpinBox, QGroupBox, QGridLayout, QScrollArea,
    QApplication
)

from config import (
    ALL_CHARSETS, HEX_FORMAT_OPTIONS, BYTE_SEPARATOR_OPTIONS,
    ODD_HEX_OPTIONS, LINE_SEPARATOR_OPTIONS
)

FONT_FAMILIES = [
    "Consolas",
    "JetBrains Mono",
    "Fira Code",
    "Cascadia Code",
    "Courier New",
    "Segoe UI",
    "Monospace"
]

FONT_SIZES = [11, 12, 13, 14, 15, 16, 17, 18, 20, 22, 24, 26]

def get_recommended_font_size() -> int:
    """Determines optimal default editor font size based on screen resolution and DPI."""
    try:
        screen = QApplication.primaryScreen()
        if not screen:
            return 13
        geom = screen.geometry()
        width = geom.width()
        height = geom.height()
        dpi = screen.logicalDotsPerInch()

        # High resolution / 4K or 2K monitors with large dimensions or high DPI
        if width >= 2560 or height >= 1440 or dpi >= 140:
            return 16
        # Standard 1080p desktop monitors (1920x1080)
        elif width >= 1800 or height >= 1000:
            return 14
        # Mid-size laptops (e.g. 1600x900, 1536x864, 1440x900)
        elif width >= 1400:
            return 13
        # Compact laptop screens (1366x768 or smaller)
        else:
            return 12
    except Exception:
        return 13

def get_panel_stylesheet(accent_hex: str, is_dark: bool = True, font_family: str = "Consolas", font_size: int = 14, bg_light: str = "#FFFFFF") -> str:
    clean_family = f"'{font_family}', 'Consolas', monospace"
    c = QColor(accent_hex)
    bg_c = QColor(bg_light) if bg_light else QColor("#FFFFFF")

    if is_dark:
        hover_convert = c.lighter(115).name()
        pressed_convert = c.darker(120).name()
        return f"""
            QFrame#PanelContainer {{
                background-color: #12141D;
                border: 1.5px solid {accent_hex};
                border-radius: 8px;
            }}
            QLabel#PanelTitle {{
                color: {accent_hex};
                font-weight: 800;
                font-size: 15px;
            }}
            QLabel#CountBadge {{
                color: #94A3B8;
                font-size: 13px;
            }}
            QLabel#WarningBadge {{
                color: #EF4444;
                font-weight: bold;
                font-size: 13px;
            }}
            QPlainTextEdit#PanelEditor {{
                background-color: #0A0B10;
                color: {accent_hex};
                font-family: {clean_family};
                font-size: {font_size}px;
                border: 1px solid #1E2230;
                border-radius: 6px;
                padding: 10px;
                selection-background-color: {accent_hex};
                selection-color: #FFFFFF;
            }}
            QPlainTextEdit#PanelEditor:focus {{
                border: 1.5px solid {accent_hex};
            }}
            QPushButton#ConvertButton {{
                background-color: {accent_hex};
                color: #FFFFFF;
                font-weight: 800;
                font-size: 13px;
                border: none;
                border-radius: 5px;
                padding: 7px 16px;
            }}
            QPushButton#ConvertButton:hover {{
                background-color: {hover_convert};
            }}
            QPushButton#ConvertButton:pressed {{
                background-color: {pressed_convert};
            }}
            QPushButton#CopyButton {{
                background-color: #1E2230;
                color: #CBD5E1;
                font-size: 13px;
                font-weight: 600;
                border: 1px solid #2E3448;
                border-radius: 5px;
                padding: 7px 14px;
            }}
            QPushButton#CopyButton:hover {{
                background-color: #2E3448;
                color: #FFFFFF;
            }}
            QPushButton#ClearButton {{
                background-color: #1E2230;
                color: #EF4444;
                font-size: 13px;
                font-weight: 600;
                border: 1px solid #2E3448;
                border-radius: 5px;
                padding: 7px 12px;
            }}
            QPushButton#ClearButton:hover {{
                background-color: #7F1D1D;
                color: #FFFFFF;
                border: 1px solid #EF4444;
            }}
        """
    else:
        # In Light mode:
        # Outer border matching panel background
        outer_border = bg_c.darker(118).name() if bg_c.isValid() else "#CBD5E1"
        hover_convert = c.darker(115).name()
        pressed_convert = c.darker(130).name()

        return f"""
            QFrame#PanelContainer {{
                background-color: {bg_light};
                border: 1.5px solid {outer_border};
                border-radius: 8px;
            }}
            QLabel#PanelTitle {{
                color: {accent_hex};
                font-weight: 800;
                font-size: 15px;
            }}
            QLabel#CountBadge {{
                color: #334155;
                font-size: 13px;
                font-weight: 600;
            }}
            QLabel#WarningBadge {{
                color: #DC2626;
                font-weight: bold;
                font-size: 13px;
            }}
            QPlainTextEdit#PanelEditor {{
                background-color: #FFFFFF;
                color: #0F172A;
                font-family: {clean_family};
                font-size: {font_size}px;
                border: none;
                border-radius: 6px;
                padding: 10px;
                selection-background-color: {accent_hex};
                selection-color: #FFFFFF;
            }}
            QPlainTextEdit#PanelEditor:focus {{
                border: 1.5px solid {accent_hex};
            }}
            QPushButton#ConvertButton {{
                background-color: {accent_hex};
                color: #FFFFFF;
                font-weight: 800;
                font-size: 13px;
                border: none;
                border-radius: 5px;
                padding: 7px 16px;
            }}
            QPushButton#ConvertButton:hover {{
                background-color: {hover_convert};
            }}
            QPushButton#ConvertButton:pressed {{
                background-color: {pressed_convert};
            }}
            QPushButton#CopyButton {{
                background-color: #FFFFFF;
                color: #1E293B;
                font-size: 13px;
                font-weight: 600;
                border: 1px solid #94A3B8;
                border-radius: 5px;
                padding: 7px 14px;
            }}
            QPushButton#CopyButton:hover {{
                background-color: #F1F5F9;
                color: #0F172A;
            }}
            QPushButton#ClearButton {{
                background-color: #FFFFFF;
                color: #DC2626;
                font-size: 13px;
                font-weight: 600;
                border: 1px solid #CBD5E1;
                border-radius: 5px;
                padding: 7px 12px;
            }}
            QPushButton#ClearButton:hover {{
                background-color: #DC2626;
                color: #FFFFFF;
                border: 1px solid #DC2626;
            }}
            QPushButton#ClearButton:pressed {{
                background-color: #B91C1C;
                color: #FFFFFF;
            }}
        """

def get_app_stylesheet(is_dark: bool = True) -> str:
    if is_dark:
        return """
            QMainWindow, QDialog {
                background-color: #0E0F14;
                color: #E2E8F0;
                font-size: 14px;
            }
            QWidget#CentralWidget, QWidget#ScrollContainer {
                background-color: #0E0F14;
            }
            QFrame#NavBar {
                background-color: #12141D;
                border-bottom: 1px solid #1E2230;
            }
            QLabel {
                color: #E2E8F0;
                font-size: 14px;
            }
            QComboBox {
                background-color: #1E2230;
                color: #F1F5F9;
                border: 1px solid #2E3448;
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 14px;
                min-height: 26px;
            }
            QComboBox:hover {
                border: 1.5px solid #3B82F6;
            }
            QComboBox::drop-down {
                border: none;
                width: 22px;
            }
            QComboBox QAbstractItemView {
                background-color: #12141D;
                color: #F1F5F9;
                border: 1px solid #2E3448;
                selection-background-color: #3B82F6;
                selection-color: #FFFFFF;
                padding: 6px;
                font-size: 14px;
            }
            QCheckBox {
                color: #CBD5E1;
                font-size: 14px;
                spacing: 8px;
                font-weight: 500;
            }
            QCheckBox::indicator {
                width: 20px;
                height: 20px;
                border-radius: 4px;
                border: 1px solid #2E3448;
                background-color: #1E2230;
            }
            QCheckBox::indicator:checked {
                background-color: #3B82F6;
                border: 1px solid #3B82F6;
            }
            QSpinBox {
                background-color: #1E2230;
                color: #F1F5F9;
                border: 1px solid #2E3448;
                border-radius: 6px;
                padding: 6px 10px;
                font-size: 14px;
                min-height: 26px;
            }
            QGroupBox {
                color: #38BDF8;
                font-weight: bold;
                font-size: 14px;
                border: 1.5px solid #1E2230;
                border-radius: 8px;
                margin-top: 14px;
                padding-top: 14px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 14px;
                padding: 0 6px;
            }
            QScrollBar:vertical {
                background: #0E0F14;
                width: 12px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #1E2230;
                min-height: 30px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical:hover {
                background: #2E3448;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
            QScrollArea {
                border: none;
                background-color: #0E0F14;
            }
            QToolTip {
                background-color: #1E2230;
                color: #FFFFFF;
                border: 1px solid #3B82F6;
                padding: 6px 12px;
                border-radius: 6px;
                font-size: 13px;
            }
        """
    else:
        return """
            QMainWindow, QDialog {
                background-color: #F8FAFC;
                color: #0F172A;
                font-size: 14px;
            }
            QWidget#CentralWidget, QWidget#ScrollContainer {
                background-color: #F8FAFC;
            }
            QFrame#NavBar {
                background-color: #FFFFFF;
                border-bottom: 1.5px solid #E2E8F0;
            }
            QLabel {
                color: #0F172A;
                font-size: 14px;
            }
            QComboBox {
                background-color: #FFFFFF;
                color: #0F172A;
                border: 1.5px solid #CBD5E1;
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 14px;
                min-height: 26px;
            }
            QComboBox:hover {
                border: 1.5px solid #0284C7;
            }
            QComboBox::drop-down {
                border: none;
                width: 22px;
            }
            QComboBox QAbstractItemView {
                background-color: #FFFFFF;
                color: #0F172A;
                border: 1px solid #CBD5E1;
                selection-background-color: #0284C7;
                selection-color: #FFFFFF;
                padding: 6px;
                font-size: 14px;
            }
            QCheckBox {
                color: #1E293B;
                font-size: 14px;
                spacing: 8px;
                font-weight: 600;
            }
            QCheckBox::indicator {
                width: 20px;
                height: 20px;
                border-radius: 4px;
                border: 1.5px solid #94A3B8;
                background-color: #FFFFFF;
            }
            QCheckBox::indicator:checked {
                background-color: #0284C7;
                border: 1.5px solid #0284C7;
            }
            QSpinBox {
                background-color: #FFFFFF;
                color: #0F172A;
                border: 1.5px solid #CBD5E1;
                border-radius: 6px;
                padding: 6px 10px;
                font-size: 14px;
                min-height: 26px;
            }
            QGroupBox {
                color: #0369A1;
                font-weight: bold;
                font-size: 14px;
                border: 1.5px solid #CBD5E1;
                border-radius: 8px;
                margin-top: 14px;
                padding-top: 14px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 14px;
                padding: 0 6px;
            }
            QScrollBar:vertical {
                background: #F8FAFC;
                width: 12px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #CBD5E1;
                min-height: 30px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical:hover {
                background: #94A3B8;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
            QScrollArea {
                border: none;
                background-color: #F8FAFC;
            }
        """


class ClearablePlainTextEdit(QPlainTextEdit):
    """Plain text edit that clears its content on focus if auto-clear is enabled."""
    def __init__(self, parent=None, get_auto_clear=None):
        super().__init__(parent)
        self.get_auto_clear = get_auto_clear

    def focusInEvent(self, event):
        if self.get_auto_clear and self.get_auto_clear():
            self.clear()
        super().focusInEvent(event)


class PanelWidget(QFrame):
    """Individual panel card representing a specific data format with light/dark styling."""
    convertRequested = Signal(str)      # Emits format name
    textChangedSignal = Signal(str)     # Emits format name

    def __init__(self, format_data: dict, get_auto_clear=None, is_dark: bool = True, font_family: str = "Consolas", font_size: int = 14, parent=None):
        super().__init__(parent)
        self.setObjectName("PanelContainer")
        self.format_name = format_data["label"]
        self.accent_hex = format_data.get("accent", "#3B82F6")
        self.bg_light = format_data.get("bg_light", "#FFFFFF")
        self.get_auto_clear = get_auto_clear
        self.is_dark = is_dark
        self.font_family = font_family
        self.font_size = font_size

        self._copy_timer = QTimer(self)
        self._copy_timer.setSingleShot(True)
        self._copy_timer.timeout.connect(lambda: self.copy_btn.setText("📋 COPY"))

        self.setup_ui()
        self.apply_panel_theme(self.is_dark, self.font_family, self.font_size)

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(10)

        # Header Row
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)

        self.title_label = QLabel(self.format_name)
        self.title_label.setObjectName("PanelTitle")
        header_layout.addWidget(self.title_label)

        self.warning_badge = QLabel("")
        self.warning_badge.setObjectName("WarningBadge")
        header_layout.addWidget(self.warning_badge)

        header_layout.addStretch()

        self.count_badge = QLabel("0 chars (0 bytes)")
        self.count_badge.setObjectName("CountBadge")
        header_layout.addWidget(self.count_badge)

        layout.addLayout(header_layout)

        # Text Editor
        self.editor = ClearablePlainTextEdit(self, get_auto_clear=self.get_auto_clear)
        self.editor.setObjectName("PanelEditor")
        self.editor.setMinimumHeight(150)
        self.editor.textChanged.connect(self._on_text_changed)
        layout.addWidget(self.editor)

        # Footer Button Row
        footer_layout = QHBoxLayout()
        footer_layout.setContentsMargins(0, 0, 0, 0)
        footer_layout.setSpacing(8)

        self.convert_btn = QPushButton("▶ CONVERT")
        self.convert_btn.setObjectName("ConvertButton")
        self.convert_btn.setCursor(Qt.PointingHandCursor)
        self.convert_btn.clicked.connect(lambda: self.convertRequested.emit(self.format_name))
        footer_layout.addWidget(self.convert_btn)

        self.copy_btn = QPushButton("📋 COPY")
        self.copy_btn.setObjectName("CopyButton")
        self.copy_btn.setCursor(Qt.PointingHandCursor)
        self.copy_btn.clicked.connect(self.copy_to_clipboard)
        footer_layout.addWidget(self.copy_btn)

        footer_layout.addStretch()

        self.clear_btn = QPushButton("✕ CLEAR")
        self.clear_btn.setObjectName("ClearButton")
        self.clear_btn.setCursor(Qt.PointingHandCursor)
        self.clear_btn.clicked.connect(self.clear_panel)
        footer_layout.addWidget(self.clear_btn)

        layout.addLayout(footer_layout)

    def apply_panel_theme(self, is_dark: bool, font_family: str = "Consolas", font_size: int = 14):
        self.is_dark = is_dark
        self.font_family = font_family
        self.font_size = font_size
        self.setStyleSheet(get_panel_stylesheet(
            self.accent_hex,
            is_dark=is_dark,
            font_family=font_family,
            font_size=font_size,
            bg_light=self.bg_light
        ))

    def _on_text_changed(self):
        self.update_count()
        self.textChangedSignal.emit(self.format_name)

    def update_count(self, hex_clean_len=None):
        text = self.get_text()
        char_len = len(text)
        byte_len = len(text.encode("utf-8", errors="ignore"))

        if self.format_name == "Hexadecimal":
            self.count_badge.setText(f"{char_len} chars ({byte_len} bytes)")
            if hex_clean_len is not None:
                if hex_clean_len % 2 != 0:
                    self.warning_badge.setText(f"⚠️ Odd hex ({hex_clean_len})")
                else:
                    self.warning_badge.setText("")
            else:
                clean = ''.join(c for c in text if c.isalnum())
                if len(clean) % 2 != 0 and len(clean) > 0:
                    self.warning_badge.setText(f"⚠️ Odd hex ({len(clean)})")
                else:
                    self.warning_badge.setText("")
        else:
            self.count_badge.setText(f"{char_len} chars ({byte_len} bytes)")
            self.warning_badge.setText("")

    def get_text(self) -> str:
        return self.editor.toPlainText()

    def set_text(self, text: str):
        self.editor.blockSignals(True)
        self.editor.setPlainText(text)
        self.editor.blockSignals(False)
        self.update_count()

    def clear_panel(self):
        self.set_text("")

    def copy_to_clipboard(self):
        clipboard = QApplication.clipboard()
        clipboard.setText(self.get_text())
        self.copy_btn.setText("Copied!")
        self._copy_timer.start(2000)


class SettingsDrawer(QFrame):
    """Collapsible settings container for all encoding, formatting, fonts & validation options."""
    optionsChanged = Signal()

    def __init__(self, is_dark: bool = True, default_font_size: int = 14, parent=None):
        super().__init__(parent)
        self.setObjectName("SettingsDrawer")
        self.is_dark = is_dark
        self.default_font_size = default_font_size
        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(14, 14, 14, 14)
        main_layout.setSpacing(14)

        grid = QGridLayout()
        grid.setSpacing(16)

        # Section 1: Encodings & Formatting
        sec1 = QGroupBox("Encoding & Typography")
        sec1_layout = QGridLayout(sec1)
        sec1_layout.setContentsMargins(14, 16, 14, 14)
        sec1_layout.setSpacing(10)

        sec1_layout.addWidget(QLabel("Character set:"), 0, 0)
        self.charset_combo = QComboBox()
        self.charset_combo.addItems(ALL_CHARSETS)
        self.charset_combo.setCurrentText("UTF-8")
        self.charset_combo.currentTextChanged.connect(self._emit_change)
        sec1_layout.addWidget(self.charset_combo, 0, 1)

        sec1_layout.addWidget(QLabel("Font family:"), 1, 0)
        self.font_family_combo = QComboBox()
        self.font_family_combo.addItems(FONT_FAMILIES)
        self.font_family_combo.setCurrentText("Consolas")
        self.font_family_combo.currentTextChanged.connect(self._emit_change)
        sec1_layout.addWidget(self.font_family_combo, 1, 1)

        sec1_layout.addWidget(QLabel("Font size:"), 2, 0)
        self.font_size_combo = QComboBox()
        for size in FONT_SIZES:
            self.font_size_combo.addItem(f"{size} pt", size)
        
        # Set default font size matching screen resolution
        default_idx = 3 # 14 pt fallback
        for idx, sz in enumerate(FONT_SIZES):
            if sz == self.default_font_size:
                default_idx = idx
                break
        self.font_size_combo.setCurrentIndex(default_idx)
        self.font_size_combo.currentIndexChanged.connect(self._emit_change)
        sec1_layout.addWidget(self.font_size_combo, 2, 1)

        sec1_layout.addWidget(QLabel("Hex format:"), 3, 0)
        self.hex_format_combo = QComboBox()
        for key, label in HEX_FORMAT_OPTIONS:
            self.hex_format_combo.addItem(label, key)
        self.hex_format_combo.currentIndexChanged.connect(self._emit_change)
        sec1_layout.addWidget(self.hex_format_combo, 3, 1)

        sec1_layout.addWidget(QLabel("Hex letter case:"), 4, 0)
        self.hex_case_combo = QComboBox()
        self.hex_case_combo.addItems(["uppercase", "lowercase"])
        self.hex_case_combo.currentTextChanged.connect(self._emit_change)
        sec1_layout.addWidget(self.hex_case_combo, 4, 1)

        sec1_layout.addWidget(QLabel("Byte separator:"), 5, 0)
        self.byte_sep_combo = QComboBox()
        for key, label in BYTE_SEPARATOR_OPTIONS:
            self.byte_sep_combo.addItem(label, key)
        self.byte_sep_combo.setCurrentIndex(1) # default space
        self.byte_sep_combo.currentIndexChanged.connect(self._emit_change)
        sec1_layout.addWidget(self.byte_sep_combo, 5, 1)

        sec1_layout.addWidget(QLabel("Line separator:"), 6, 0)
        self.line_sep_combo = QComboBox()
        self.line_sep_combo.addItems(LINE_SEPARATOR_OPTIONS)
        self.line_sep_combo.currentTextChanged.connect(self._emit_change)
        sec1_layout.addWidget(self.line_sep_combo, 6, 1)

        sec1_layout.addWidget(QLabel("Bytes per line (0=off):"), 7, 0)
        self.bytes_per_line_spin = QSpinBox()
        self.bytes_per_line_spin.setRange(0, 256)
        self.bytes_per_line_spin.setValue(0)
        self.bytes_per_line_spin.valueChanged.connect(self._emit_change)
        sec1_layout.addWidget(self.bytes_per_line_spin, 7, 1)

        grid.addWidget(sec1, 0, 0)

        # Section 2: Execution Options
        sec2 = QGroupBox("Execution Modes")
        sec2_layout = QVBoxLayout(sec2)
        sec2_layout.setContentsMargins(14, 16, 14, 14)
        sec2_layout.setSpacing(12)

        self.live_preview_cb = QCheckBox("Live Preview (auto-convert)")
        self.live_preview_cb.stateChanged.connect(self._emit_change)
        sec2_layout.addWidget(self.live_preview_cb)

        self.line_by_line_cb = QCheckBox("Process Line by Line")
        self.line_by_line_cb.stateChanged.connect(self._emit_change)
        sec2_layout.addWidget(self.line_by_line_cb)

        self.final_newline_cb = QCheckBox("Insert Final Newline")
        self.final_newline_cb.stateChanged.connect(self._emit_change)
        sec2_layout.addWidget(self.final_newline_cb)

        sec2_layout.addStretch()
        grid.addWidget(sec2, 0, 1)

        # Section 3: Hex Decoding & Validation Rules
        sec3 = QGroupBox("Hex Decoding & Validation Rules")
        sec3_layout = QGridLayout(sec3)
        sec3_layout.setContentsMargins(14, 16, 14, 14)
        sec3_layout.setSpacing(10)

        self.strict_cb = QCheckBox("Strict validation (reject non-hex)")
        self.strict_cb.stateChanged.connect(self._emit_change)
        sec3_layout.addWidget(self.strict_cb, 0, 0, 1, 2)

        self.prefix_0x_cb = QCheckBox("Accept 0x prefix")
        self.prefix_0x_cb.setChecked(True)
        self.prefix_0x_cb.stateChanged.connect(self._emit_change)
        sec3_layout.addWidget(self.prefix_0x_cb, 1, 0, 1, 2)

        self.x_escape_cb = QCheckBox(r"Accept \xHH escapes")
        self.x_escape_cb.setChecked(True)
        self.x_escape_cb.stateChanged.connect(self._emit_change)
        sec3_layout.addWidget(self.x_escape_cb, 2, 0, 1, 2)

        self.percent_cb = QCheckBox("Accept %HH encoding")
        self.percent_cb.setChecked(True)
        self.percent_cb.stateChanged.connect(self._emit_change)
        sec3_layout.addWidget(self.percent_cb, 3, 0, 1, 2)

        self.separators_cb = QCheckBox("Allow separators / whitespace")
        self.separators_cb.setChecked(True)
        self.separators_cb.stateChanged.connect(self._emit_change)
        sec3_layout.addWidget(self.separators_cb, 4, 0, 1, 2)

        self.ignore_non_hex_cb = QCheckBox("Ignore non-hex characters")
        self.ignore_non_hex_cb.stateChanged.connect(self._emit_change)
        sec3_layout.addWidget(self.ignore_non_hex_cb, 5, 0, 1, 2)

        sec3_layout.addWidget(QLabel("Odd hex digits:"), 6, 0)
        self.odd_hex_combo = QComboBox()
        self.odd_hex_combo.addItems(ODD_HEX_OPTIONS)
        self.odd_hex_combo.currentTextChanged.connect(self._emit_change)
        sec3_layout.addWidget(self.odd_hex_combo, 6, 1)

        grid.addWidget(sec3, 0, 2)

        main_layout.addLayout(grid)

    def _emit_change(self):
        self.optionsChanged.emit()

    def get_options(self) -> dict:
        return {
            "charset": self.charset_combo.currentText(),
            "font_family": self.font_family_combo.currentText(),
            "font_size": self.font_size_combo.currentData() or self.default_font_size,
            "hex_format": self.hex_format_combo.currentData() or "plain",
            "hex_case": self.hex_case_combo.currentText(),
            "byte_separator": self.byte_sep_combo.currentData() or "space",
            "line_separator": self.line_sep_combo.currentText(),
            "bytes_per_line": self.bytes_per_line_spin.value(),
            "live_preview": self.live_preview_cb.isChecked(),
            "process_line_by_line": self.line_by_line_cb.isChecked(),
            "insert_final_newline": self.final_newline_cb.isChecked(),
            "strict_validation": self.strict_cb.isChecked(),
            "accept_0x_prefix": self.prefix_0x_cb.isChecked(),
            "accept_x_escape": self.x_escape_cb.isChecked(),
            "accept_percent_escape": self.percent_cb.isChecked(),
            "allow_separators": self.separators_cb.isChecked(),
            "ignore_non_hex": self.ignore_non_hex_cb.isChecked(),
            "odd_hex_action": self.odd_hex_combo.currentText()
        }

    def set_options(self, opts: dict):
        """Restore settings drawer controls without triggering redundant change signals."""
        widgets = [
            self.charset_combo, self.font_family_combo, self.font_size_combo,
            self.hex_format_combo, self.hex_case_combo, self.byte_sep_combo,
            self.line_sep_combo, self.bytes_per_line_spin, self.live_preview_cb,
            self.line_by_line_cb, self.final_newline_cb, self.strict_cb,
            self.prefix_0x_cb, self.x_escape_cb, self.percent_cb,
            self.separators_cb, self.ignore_non_hex_cb, self.odd_hex_combo
        ]
        for w in widgets:
            w.blockSignals(True)
        try:
            if "charset" in opts:
                self.charset_combo.setCurrentText(opts["charset"])
            if "font_family" in opts:
                self.font_family_combo.setCurrentText(opts["font_family"])
            if "font_size" in opts:
                idx = self.font_size_combo.findData(int(opts["font_size"]))
                if idx >= 0:
                    self.font_size_combo.setCurrentIndex(idx)
            if "hex_format" in opts:
                idx = self.hex_format_combo.findData(opts["hex_format"])
                if idx >= 0:
                    self.hex_format_combo.setCurrentIndex(idx)
            if "hex_case" in opts:
                self.hex_case_combo.setCurrentText(opts["hex_case"])
            if "byte_separator" in opts:
                idx = self.byte_sep_combo.findData(opts["byte_separator"])
                if idx >= 0:
                    self.byte_sep_combo.setCurrentIndex(idx)
            if "line_separator" in opts:
                self.line_sep_combo.setCurrentText(opts["line_separator"])
            if "bytes_per_line" in opts:
                self.bytes_per_line_spin.setValue(int(opts["bytes_per_line"]))
            if "live_preview" in opts:
                self.live_preview_cb.setChecked(bool(opts["live_preview"]))
            if "process_line_by_line" in opts:
                self.line_by_line_cb.setChecked(bool(opts["process_line_by_line"]))
            if "insert_final_newline" in opts:
                self.final_newline_cb.setChecked(bool(opts["insert_final_newline"]))
            if "strict_validation" in opts:
                self.strict_cb.setChecked(bool(opts["strict_validation"]))
            if "accept_0x_prefix" in opts:
                self.prefix_0x_cb.setChecked(bool(opts["accept_0x_prefix"]))
            if "accept_x_escape" in opts:
                self.x_escape_cb.setChecked(bool(opts["accept_x_escape"]))
            if "accept_percent_escape" in opts:
                self.percent_cb.setChecked(bool(opts["accept_percent_escape"]))
            if "allow_separators" in opts:
                self.separators_cb.setChecked(bool(opts["allow_separators"]))
            if "ignore_non_hex" in opts:
                self.ignore_non_hex_cb.setChecked(bool(opts["ignore_non_hex"]))
            if "odd_hex_action" in opts:
                self.odd_hex_combo.setCurrentText(opts["odd_hex_action"])
        finally:
            for w in widgets:
                w.blockSignals(False)
