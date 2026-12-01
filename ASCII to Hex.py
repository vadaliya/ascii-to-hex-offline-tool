"""
ASCII to Hex ...and other free text conversion tools
Modern PySide6 (Qt6) desktop application featuring a dark obsidian theme,
neon syntax accent cards, omni-directional conversion, responsive grid layout,
and screen-resolution aware responsive font scaling.
"""

import os
import sys
from PySide6.QtCore import Qt, QSize, QSettings
from PySide6.QtGui import QIcon, QFont, QCursor
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QGridLayout, QLabel, QPushButton,
    QComboBox, QCheckBox, QScrollArea, QFrame,
    QMessageBox
)

from config import (
    FIELDS_DATA, ALL_CHARSETS, HEX_FORMAT_OPTIONS,
    BYTE_SEPARATOR_OPTIONS
)
from converters import ConverterEngine
from pyside_components import (
    PanelWidget, SettingsDrawer, get_app_stylesheet,
    FONT_FAMILIES, FONT_SIZES, get_recommended_font_size
)
from pyside_encoding_viewer import PySideEncodingViewer

def get_asset_path(filename):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, filename)
    return os.path.join(os.path.abspath("."), filename)

class AsciiToHexApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ASCII to Hex ...and other free text conversion tools")

        icon_path = get_asset_path("ASCII_to_HEX.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        # Detect optimal default font size based on screen resolution and DPI
        self.default_font_size = get_recommended_font_size()

        # Window state
        self.settings = QSettings("AsciiToHex", "AsciiToHexOfflineTool")
        self.is_dark = True
        self.auto_clear = False
        self.active_source_field = None
        self.panels = {}
        self.current_cols = 4

        self.setup_ui()

        # Initialize window size to ~90% screen size (overridden if saved geometry exists)
        screen = QApplication.primaryScreen().geometry()
        self.resize(int(screen.width() * 0.90), int(screen.height() * 0.88))
        self.setMinimumSize(850, 600)

        self.load_settings()
        self.apply_theme()

    def setup_ui(self):
        # Central widget
        self.central_widget = QWidget()
        self.central_widget.setObjectName("CentralWidget")
        self.setCentralWidget(self.central_widget)

        self.root_layout = QVBoxLayout(self.central_widget)
        self.root_layout.setContentsMargins(0, 0, 0, 0)
        self.root_layout.setSpacing(0)

        # Top Navigation Bar
        self.navbar = QFrame()
        self.navbar.setObjectName("NavBar")
        nav_layout = QHBoxLayout(self.navbar)
        nav_layout.setContentsMargins(18, 12, 18, 12)
        nav_layout.setSpacing(14)

        # Title / Subtitle Frame
        title_box = QVBoxLayout()
        title_box.setSpacing(2)

        self.title_lbl = QLabel("ASCII to Hex")
        self.title_lbl.setObjectName("AppTitleLabel")
        title_box.addWidget(self.title_lbl)

        self.sub_lbl = QLabel("...and other free text conversion tools")
        self.sub_lbl.setObjectName("AppSubtitleLabel")
        title_box.addWidget(self.sub_lbl)

        nav_layout.addLayout(title_box)
        nav_layout.addStretch()

        # Quick Controls Frame
        qc_layout = QHBoxLayout()
        qc_layout.setSpacing(12)

        # Quick Charset
        qc_layout.addWidget(QLabel("Charset:"))
        self.quick_cs_combo = QComboBox()
        self.quick_cs_combo.addItems(ALL_CHARSETS)
        self.quick_cs_combo.setCurrentText("UTF-8")
        self.quick_cs_combo.currentTextChanged.connect(self._on_quick_charset_changed)
        qc_layout.addWidget(self.quick_cs_combo)

        # Quick Hex Format
        qc_layout.addWidget(QLabel("Hex:"))
        self.quick_hex_combo = QComboBox()
        for key, label in HEX_FORMAT_OPTIONS:
            self.quick_hex_combo.addItem(label, key)
        self.quick_hex_combo.currentIndexChanged.connect(self._on_quick_hex_changed)
        qc_layout.addWidget(self.quick_hex_combo)

        # Quick Font Size (Initialized with resolution-aware recommended default)
        qc_layout.addWidget(QLabel("Font Size:"))
        self.quick_font_size_combo = QComboBox()
        default_idx = 3 # 14 pt fallback
        for idx, sz in enumerate(FONT_SIZES):
            self.quick_font_size_combo.addItem(f"{sz} pt", sz)
            if sz == self.default_font_size:
                default_idx = idx
        self.quick_font_size_combo.setCurrentIndex(default_idx)
        self.quick_font_size_combo.currentIndexChanged.connect(self._on_quick_font_size_changed)
        qc_layout.addWidget(self.quick_font_size_combo)

        # Live Preview Checkbox
        self.live_cb = QCheckBox("Live Preview")
        self.live_cb.stateChanged.connect(self._on_quick_live_changed)
        qc_layout.addWidget(self.live_cb)

        # Auto Clear Checkbox
        self.auto_clear_cb = QCheckBox("Auto-Clear")
        self.auto_clear_cb.stateChanged.connect(self._on_auto_clear_changed)
        qc_layout.addWidget(self.auto_clear_cb)

        # Settings Drawer Toggle Button
        self.settings_btn = QPushButton("⚙ All Settings ▼")
        self.settings_btn.setCursor(Qt.PointingHandCursor)
        self.settings_btn.setStyleSheet("""
            QPushButton {
                background-color: #00838F;
                color: #FFFFFF;
                font-weight: bold;
                font-size: 13px;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background-color: #0097A7;
            }
        """)
        self.settings_btn.clicked.connect(self.toggle_settings_drawer)
        qc_layout.addWidget(self.settings_btn)

        # ASCII Table Button
        self.ascii_table_btn = QPushButton("📖 ASCII Table")
        self.ascii_table_btn.setCursor(Qt.PointingHandCursor)
        self.ascii_table_btn.setStyleSheet("""
            QPushButton {
                background-color: #15803D;
                color: #FFFFFF;
                font-weight: bold;
                font-size: 13px;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background-color: #16A34A;
            }
        """)
        self.ascii_table_btn.clicked.connect(self.open_ascii_table)
        qc_layout.addWidget(self.ascii_table_btn)

        # Dark Mode Toggle Button
        self.theme_btn = QPushButton("🌙 Dark Obsidian")
        self.theme_btn.setCursor(Qt.PointingHandCursor)
        self.theme_btn.clicked.connect(self.toggle_theme)
        qc_layout.addWidget(self.theme_btn)

        # Clear All Button
        self.clear_all_btn = QPushButton("🧹 Clear All")
        self.clear_all_btn.setCursor(Qt.PointingHandCursor)
        self.clear_all_btn.setStyleSheet("""
            QPushButton {
                background-color: #991B1B;
                color: #FFFFFF;
                font-weight: bold;
                font-size: 13px;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background-color: #B91C1C;
            }
        """)
        self.clear_all_btn.clicked.connect(self.clear_all)
        qc_layout.addWidget(self.clear_all_btn)

        nav_layout.addLayout(qc_layout)
        self.root_layout.addWidget(self.navbar)

        # Main Scrollable Area
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_container = QWidget()
        self.scroll_container.setObjectName("ScrollContainer")
        self.scroll_layout = QVBoxLayout(self.scroll_container)
        self.scroll_layout.setContentsMargins(18, 16, 18, 18)
        self.scroll_layout.setSpacing(14)

        # Collapsible Settings Drawer
        self.settings_drawer = SettingsDrawer(is_dark=self.is_dark, default_font_size=self.default_font_size)
        self.settings_drawer.setVisible(False)
        self.settings_drawer.optionsChanged.connect(self._on_settings_changed)
        self.scroll_layout.addWidget(self.settings_drawer)

        # 8-Panel Grid Area
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(14)

        for i, data in enumerate(FIELDS_DATA):
            panel = PanelWidget(
                format_data=data,
                get_auto_clear=lambda: self.auto_clear,
                is_dark=self.is_dark,
                font_family="Consolas",
                font_size=self.default_font_size
            )
            panel.convertRequested.connect(self.convert)
            panel.textChangedSignal.connect(self._on_panel_text_changed)
            self.panels[data["label"]] = panel

        self.scroll_layout.addLayout(self.grid_layout)
        self.scroll_area.setWidget(self.scroll_container)
        self.root_layout.addWidget(self.scroll_area)

        self.realign_grid()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.realign_grid()

    def realign_grid(self):
        width = self.width()
        # Responsive column layout:
        # >= 1350px -> 4 columns (2 rows of 4)
        # >= 950px  -> 3 columns
        # >= 650px  -> 2 columns
        # < 650px   -> 1 column
        cols = 4 if width >= 1350 else 3 if width >= 950 else 2 if width >= 650 else 1
        if cols == self.current_cols and hasattr(self, "_grid_initialized"):
            return

        self.current_cols = cols
        self._grid_initialized = True

        for i, (name, panel) in enumerate(self.panels.items()):
            self.grid_layout.removeWidget(panel)
            r = i // cols
            c = i % cols
            self.grid_layout.addWidget(panel, r, c)

        for c in range(cols):
            self.grid_layout.setColumnStretch(c, 1)

    def get_options(self) -> dict:
        return self.settings_drawer.get_options()

    def convert(self, source_format: str):
        if source_format not in self.panels:
            return

        raw_text = self.panels[source_format].get_text()
        if not raw_text and source_format != "Text (ASCII / ANSI)":
            return

        self.active_source_field = source_format
        options = self.get_options()

        try:
            results = ConverterEngine.convert_data(raw_text, source_format, options)
            for field_name, panel in self.panels.items():
                if field_name == source_format:
                    panel.update_count()
                    continue
                val = results.get(field_name, "")
                panel.set_text(val)
        except ValueError as err:
            QMessageBox.critical(self, "Conversion Error", str(err))
        except Exception as err:
            QMessageBox.critical(self, "Conversion Error", f"An unexpected error occurred: {err}")

    def _on_panel_text_changed(self, source_format: str):
        if self.live_cb.isChecked():
            self.convert(source_format)

    def _on_quick_charset_changed(self, text: str):
        self.settings_drawer.charset_combo.blockSignals(True)
        self.settings_drawer.charset_combo.setCurrentText(text)
        self.settings_drawer.charset_combo.blockSignals(False)
        self._on_settings_changed()

    def _on_quick_hex_changed(self, index: int):
        self.settings_drawer.hex_format_combo.blockSignals(True)
        self.settings_drawer.hex_format_combo.setCurrentIndex(index)
        self.settings_drawer.hex_format_combo.blockSignals(False)
        self._on_settings_changed()

    def _on_quick_font_size_changed(self, index: int):
        self.settings_drawer.font_size_combo.blockSignals(True)
        self.settings_drawer.font_size_combo.setCurrentIndex(index)
        self.settings_drawer.font_size_combo.blockSignals(False)
        self._on_settings_changed()

    def _on_quick_live_changed(self, state):
        is_checked = (state == Qt.Checked or state == 2)
        self.settings_drawer.live_preview_cb.blockSignals(True)
        self.settings_drawer.live_preview_cb.setChecked(is_checked)
        self.settings_drawer.live_preview_cb.blockSignals(False)
        self._on_settings_changed()

    def _on_auto_clear_changed(self, state):
        self.auto_clear = (state == Qt.Checked or state == 2)
        self.save_settings()

    def _sync_quick_controls(self, opts: dict):
        """Synchronize top navbar quick controls with SettingsDrawer options."""
        self.quick_cs_combo.blockSignals(True)
        self.quick_cs_combo.setCurrentText(opts["charset"])
        self.quick_cs_combo.blockSignals(False)

        self.quick_hex_combo.blockSignals(True)
        hex_idx = self.quick_hex_combo.findData(opts["hex_format"])
        if hex_idx >= 0:
            self.quick_hex_combo.setCurrentIndex(hex_idx)
        self.quick_hex_combo.blockSignals(False)

        self.quick_font_size_combo.blockSignals(True)
        size_idx = self.settings_drawer.font_size_combo.currentIndex()
        if 0 <= size_idx < self.quick_font_size_combo.count():
            self.quick_font_size_combo.setCurrentIndex(size_idx)
        self.quick_font_size_combo.blockSignals(False)

        self.live_cb.blockSignals(True)
        self.live_cb.setChecked(bool(opts.get("live_preview", False)))
        self.live_cb.blockSignals(False)

    def _on_settings_changed(self):
        opts = self.get_options()

        # Update typography across all 8 panels
        font_family = opts.get("font_family", "Consolas")
        font_size = int(opts.get("font_size", self.default_font_size))

        for panel in self.panels.values():
            panel.apply_panel_theme(self.is_dark, font_family=font_family, font_size=font_size)

        self._sync_quick_controls(opts)
        self.save_settings()

        if self.active_source_field and self.panels[self.active_source_field].get_text():
            self.convert(self.active_source_field)

    def toggle_settings_drawer(self):
        is_vis = not self.settings_drawer.isVisible()
        self.settings_drawer.setVisible(is_vis)
        if is_vis:
            self.settings_btn.setText("⚙ All Settings ▲")
            self.settings_btn.setStyleSheet("""
                QPushButton {
                    background-color: #00695C;
                    color: #FFFFFF;
                    font-weight: bold;
                    font-size: 13px;
                    border: none;
                    border-radius: 6px;
                    padding: 8px 16px;
                }
            """)
        else:
            self.settings_btn.setText("⚙ All Settings ▼")
            self.settings_btn.setStyleSheet("""
                QPushButton {
                    background-color: #00838F;
                    color: #FFFFFF;
                    font-weight: bold;
                    font-size: 13px;
                    border: none;
                    border-radius: 6px;
                    padding: 8px 16px;
                }
                QPushButton:hover {
                    background-color: #0097A7;
                }
            """)

    def open_ascii_table(self):
        dialog = PySideEncodingViewer(is_dark=self.is_dark, parent=self)
        dialog.exec()

    def toggle_theme(self):
        self.is_dark = not self.is_dark
        self.apply_theme()
        self.save_settings()

    def apply_theme(self):
        self.setStyleSheet(get_app_stylesheet(self.is_dark))
        opts = self.get_options()
        font_family = opts.get("font_family", "Consolas")
        font_size = int(opts.get("font_size", self.default_font_size))

        for panel in self.panels.values():
            panel.apply_panel_theme(self.is_dark, font_family=font_family, font_size=font_size)

        if self.is_dark:
            self.title_lbl.setStyleSheet("font-size: 22px; font-weight: 800; color: #FFFFFF;")
            self.sub_lbl.setStyleSheet("font-size: 13px; color: #94A3B8;")
            self.theme_btn.setText("🌙 Dark Obsidian")
            self.theme_btn.setStyleSheet("""
                QPushButton {
                    background-color: #1E2230;
                    color: #E2E8F0;
                    font-weight: bold;
                    font-size: 13px;
                    border: 1px solid #2E3448;
                    border-radius: 6px;
                    padding: 8px 16px;
                }
                QPushButton:hover {
                    background-color: #2E3448;
                    color: #FFFFFF;
                }
            """)
        else:
            self.title_lbl.setStyleSheet("font-size: 22px; font-weight: 800; color: #0F172A;")
            self.sub_lbl.setStyleSheet("font-size: 13px; color: #475569;")
            self.theme_btn.setText("☀ Modern Light")
            self.theme_btn.setStyleSheet("""
                QPushButton {
                    background-color: #FFFFFF;
                    color: #0F172A;
                    font-weight: bold;
                    font-size: 13px;
                    border: 1.5px solid #CBD5E1;
                    border-radius: 6px;
                    padding: 8px 16px;
                }
                QPushButton:hover {
                    background-color: #E2E8F0;
                }
            """)

    def clear_all(self):
        for panel in self.panels.values():
            panel.clear_panel()
        self.active_source_field = None

    def load_settings(self):
        """Load persisted user preferences and window geometry from QSettings."""
        self.is_dark = self.settings.value("ui/is_dark", True, type=bool)
        self.auto_clear = self.settings.value("ui/auto_clear", False, type=bool)

        self.auto_clear_cb.blockSignals(True)
        self.auto_clear_cb.setChecked(self.auto_clear)
        self.auto_clear_cb.blockSignals(False)

        defaults = self.settings_drawer.get_options()
        loaded = {}
        for key, default_val in defaults.items():
            if isinstance(default_val, bool):
                loaded[key] = self.settings.value(f"options/{key}", default_val, type=bool)
            elif isinstance(default_val, int):
                loaded[key] = self.settings.value(f"options/{key}", default_val, type=int)
            else:
                loaded[key] = self.settings.value(f"options/{key}", default_val, type=str)

        self.settings_drawer.set_options(loaded)
        self._sync_quick_controls(self.get_options())

        geometry = self.settings.value("ui/geometry")
        if geometry:
            self.restoreGeometry(geometry)

    def save_settings(self):
        """Persist all user preferences and window geometry to QSettings."""
        self.settings.setValue("ui/is_dark", self.is_dark)
        self.settings.setValue("ui/auto_clear", self.auto_clear)
        self.settings.setValue("ui/geometry", self.saveGeometry())

        for key, val in self.get_options().items():
            self.settings.setValue(f"options/{key}", val)
        self.settings.sync()

    def closeEvent(self, event):
        self.save_settings()
        super().closeEvent(event)

def main():
    app = QApplication(sys.argv)
    window = AsciiToHexApp()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()