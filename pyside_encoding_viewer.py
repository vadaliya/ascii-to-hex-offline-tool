"""
PySide6 ASCII & Extended Character Set Table Viewer.
Provides comprehensive 0-255 code point exploration, search, character details,
explanatory charset notes, HTML entity numbers/names, and escape formatting across
ASCII, Windows Code Pages, and ISO-8859 standards with full Light & Dark mode support.
"""

import html
import html.entities
import sys
import unicodedata
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QCursor
from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QComboBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QFrame, QApplication,
    QGridLayout, QMessageBox
)

NAMED_HTML_ENTITIES = {
    33: '&excl;', 34: '&quot;', 35: '&num;', 36: '&dollar;', 37: '&percent;',
    38: '&amp;', 39: '&apos;', 40: '&lpar;', 41: '&rpar;', 42: '&ast;',
    43: '&plus;', 44: '&comma;', 45: '&period;', 47: '&sol;', 58: '&colon;',
    59: '&semi;', 60: '&lt;', 61: '&equals;', 62: '&gt;', 63: '&quest;',
    64: '&commat;', 91: '&lsqb;', 92: '&bsol;', 93: '&rsqb;', 94: '&hat;',
    95: '&lowbar;', 96: '&grave;', 123: '&lcub;', 124: '&verbar;', 125: '&rcub;',
    126: '&tilde;', 160: '&nbsp;', 161: '&iexcl;', 162: '&cent;', 163: '&pound;',
    164: '&curren;', 165: '&yen;', 166: '&brvbar;', 167: '&sect;', 168: '&uml;',
    169: '&copy;', 170: '&ordf;', 171: '&laquo;', 172: '&not;', 173: '&shy;',
    174: '&reg;', 175: '&macr;', 176: '&deg;', 177: '&plusmn;', 178: '&sup2;',
    179: '&sup3;', 180: '&acute;', 181: '&micro;', 182: '&para;', 183: '&middot;',
    184: '&cedil;', 185: '&sup1;', 186: '&ordm;', 187: '&raquo;', 188: '&frac14;',
    189: '&frac12;', 190: '&frac34;', 191: '&iquest;', 215: '&times;', 247: '&divide;'
}

CHARSET_REGISTRY = {
    'CP1252': {
        'display_name': 'Windows-1252 (Western Europe & Standard Extended)',
        'codec': 'cp1252',
        'extended_note': 'Extended Windows-1252 Range (0x80-0xFF): 8-bit single-byte character encoding widely used in Western European languages. Superset of ISO-8859-1 (ISO Latin-1) that places displayable typographic symbols (like €, ‰, ™, §) into the 128-159 range.'
    },
    'ASCII': {
        'display_name': 'ASCII (Standard 7-bit / English)',
        'codec': 'ascii',
        'extended_note': 'Standard 7-bit American National Standard Code for Information Interchange (ANSI X3.4-1986 / ISO 646) defining code points 0 through 127.'
    },
    'CP437': {
        'display_name': 'CP437 (Code Page 437 - MS-DOS OEM)',
        'codec': 'cp437',
        'extended_note': 'Extended Code Page 437 Range (0x80-0xFF): Original IBM PC hardware character encoding (OEM 437 / MS-DOS Latin US) featuring accented Latin letters, graphic box-drawing border characters, and mathematical symbols.'
    },
    'CP1250': {
        'display_name': 'Windows-1250 (Central Europe)',
        'codec': 'cp1250',
        'extended_note': 'Extended Windows-1250 Range (0x80-0xFF): 8-bit single-byte character encoding introduced by Microsoft for Central and Eastern European languages based on ISO-8859-2.'
    },
    'CP1251': {
        'display_name': 'Windows-1251 (Cyrillic)',
        'codec': 'cp1251',
        'extended_note': 'Extended Windows-1251 Range (0x80-0xFF): 8-bit single-byte character encoding introduced by Microsoft for Cyrillic script languages based on ISO-8859-5.'
    },
    'CP1253': {
        'display_name': 'Windows-1253 (Greek)',
        'codec': 'cp1253',
        'extended_note': 'Extended Windows-1253 Range (0x80-0xFF): Single-byte code page introduced by Microsoft for modern Greek script, based on ISO-8859-7.'
    },
    'CP1254': {
        'display_name': 'Windows-1254 (Turkish)',
        'codec': 'cp1254',
        'extended_note': 'Extended Windows-1254 Range (0x80-0xFF): Single-byte code page introduced by Microsoft for Turkish script, based on ISO-8859-9.'
    },
    'CP1255': {
        'display_name': 'Windows-1255 (Hebrew)',
        'codec': 'cp1255',
        'extended_note': 'Extended Windows-1255 Range (0x80-0xFF): Single-byte code page designed for Hebrew script, based on ISO-8859-8.'
    },
    'CP1256': {
        'display_name': 'Windows-1256 (Arabic)',
        'codec': 'cp1256',
        'extended_note': 'Extended Windows-1256 Range (0x80-0xFF): Single-byte code page designed for Arabic script.'
    },
    'CP1257': {
        'display_name': 'Windows-1257 (Baltic Rim)',
        'codec': 'cp1257',
        'extended_note': 'Extended Windows-1257 Range (0x80-0xFF): Single-byte code page designed for Baltic languages.'
    },
    'CP1258': {
        'display_name': 'Windows-1258 (Vietnam)',
        'codec': 'cp1258',
        'extended_note': 'Extended Windows-1258 Range (0x80-0xFF): Single-byte code page designed for Vietnamese language with tone marks.'
    },
    'ISO-8859-1': {
        'display_name': 'ISO-8859-1 (Latin-1 / Western Europe)',
        'codec': 'iso-8859-1',
        'extended_note': 'Extended ISO-8859-1 Range (0x80-0xFF): ISO specification for Western European languages.'
    },
    'ISO-8859-2': {
        'display_name': 'ISO-8859-2 (Latin-2 / Central Europe)',
        'codec': 'iso-8859-2',
        'extended_note': 'Extended ISO-8859-2 Range (0x80-0xFF): ISO specification for Central European languages.'
    },
    'ISO-8859-3': {
        'display_name': 'ISO-8859-3 (Latin-3 / South Europe)',
        'codec': 'iso-8859-3',
        'extended_note': 'Extended ISO-8859-3 Range (0x80-0xFF): ISO specification for Southern European languages.'
    },
    'ISO-8859-4': {
        'display_name': 'ISO-8859-4 (Latin-4 / North Europe)',
        'codec': 'iso-8859-4',
        'extended_note': 'Extended ISO-8859-4 Range (0x80-0xFF): ISO specification for Northern European languages.'
    },
    'ISO-8859-5': {
        'display_name': 'ISO-8859-5 (Latin/Cyrillic)',
        'codec': 'iso-8859-5',
        'extended_note': 'Extended ISO-8859-5 Range (0x80-0xFF): ISO specification for Cyrillic scripts.'
    },
    'ISO-8859-6': {
        'display_name': 'ISO-8859-6 (Latin/Arabic)',
        'codec': 'iso-8859-6',
        'extended_note': 'Extended ISO-8859-6 Range (0x80-0xFF): ISO specification for Arabic script.'
    },
    'ISO-8859-7': {
        'display_name': 'ISO-8859-7 (Latin/Greek)',
        'codec': 'iso-8859-7',
        'extended_note': 'Extended ISO-8859-7 Range (0x80-0xFF): ISO specification for modern Greek language.'
    },
    'ISO-8859-8': {
        'display_name': 'ISO-8859-8 (Latin/Hebrew)',
        'codec': 'iso-8859-8',
        'extended_note': 'Extended ISO-8859-8 Range (0x80-0xFF): ISO specification for Hebrew script.'
    },
    'ISO-8859-9': {
        'display_name': 'ISO-8859-9 (Latin-5 / Turkish)',
        'codec': 'iso-8859-9',
        'extended_note': 'Extended ISO-8859-9 Range (0x80-0xFF): ISO specification for Turkish language.'
    },
    'ISO-8859-10': {
        'display_name': 'ISO-8859-10 (Latin-6 / Nordic)',
        'codec': 'iso-8859-10',
        'extended_note': 'Extended ISO-8859-10 Range (0x80-0xFF): ISO specification for Nordic languages.'
    },
    'ISO-8859-11': {
        'display_name': 'ISO-8859-11 (Latin/Thai)',
        'codec': 'iso-8859-11',
        'extended_note': 'Extended ISO-8859-11 Range (0x80-0xFF): ISO specification for Thai script.'
    }
}

CONTROL_CHARS = {
    0: ('NUL', 'Null character'), 1: ('SOH', 'Start of Heading'), 2: ('STX', 'Start of Text'), 3: ('ETX', 'End of Text'),
    4: ('EOT', 'End of Transmission'), 5: ('ENQ', 'Enquiry'), 6: ('ACK', 'Acknowledge'), 7: ('BEL', 'Bell, Alert'),
    8: ('BS', 'Backspace'), 9: ('HT', 'Horizontal Tab'), 10: ('LF', 'Line Feed'), 11: ('VT', 'Vertical Tabulation'),
    12: ('FF', 'Form Feed'), 13: ('CR', 'Carriage Return'), 14: ('SO', 'Shift Out'), 15: ('SI', 'Shift In'),
    16: ('DLE', 'Data Link Escape'), 17: ('DC1', 'Device Control One (XON)'), 18: ('DC2', 'Device Control Two'),
    19: ('DC3', 'Device Control Three (XOFF)'), 20: ('DC4', 'Device Control Four'), 21: ('NAK', 'Negative Acknowledge'),
    22: ('SYN', 'Synchronous Idle'), 23: ('ETB', 'End of Transmission Block'), 24: ('CAN', 'Cancel'), 25: ('EM', 'End of medium'),
    26: ('SUB', 'Substitute'), 27: ('ESC', 'Escape'), 28: ('FS', 'File Separator'), 29: ('GS', 'Group Separator'),
    30: ('RS', 'Record Separator'), 31: ('US', 'Unit Separator'), 127: ('DEL', 'Delete')
}

def decode_code_point(code: int, charset_key: str):
    """Accurately decode a 0-255 code point into character glyph, HTML entity, and name."""
    if not (0 <= code <= 255):
        return ('?', f'&#{code};', '-', 'Out of range')
    if code in CONTROL_CHARS:
        sym, desc = CONTROL_CHARS[code]
        return (sym, f'&#{code};', '-', desc)
    if code == 32:
        return ('␣', '&#32;', '&nbsp;', 'Space')
    if code == 127:
        return ('DEL', '&#127;', '-', 'Delete')

    codec = CHARSET_REGISTRY.get(charset_key, {}).get('codec', 'cp1252')
    try:
        char_obj = bytes([code]).decode(codec)
    except Exception:
        try:
            char_obj = bytes([code]).decode('cp1252')
        except Exception:
            char_obj = chr(code)

    if ord(char_obj) < 32 or unicodedata.category(char_obj) in ('Cc', 'Cs', 'Cn'):
        desc = 'Control / Unassigned'
    else:
        try:
            desc = unicodedata.name(char_obj, 'Extended Character').title()
        except Exception:
            desc = 'Extended Character'

    html_num = f'&#{code};'
    cp_val = ord(char_obj)
    if cp_val in NAMED_HTML_ENTITIES:
        html_name = NAMED_HTML_ENTITIES[cp_val]
    elif cp_val in html.entities.codepoint2name:
        html_name = f'&{html.entities.codepoint2name[cp_val]};'
    else:
        html_name = '-'

    return (char_obj, html_num, html_name, desc)


class CharacterInspectorDialog(QDialog):
    """Modal dialog displaying in-depth character metadata, overview note, and copy buttons."""
    def __init__(self, code_val: int, char_str: str, desc_str: str, charset_key: str, is_dark: bool = True, parent=None):
        super().__init__(parent)
        self.code_val = code_val
        self.char_str = char_str
        self.desc_str = desc_str
        self.charset_key = charset_key
        self.is_dark = is_dark
        self.setWindowTitle(f"Character Inspector - Code Point {code_val} (0x{code_val:02X})")
        self.setMinimumWidth(580)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 22, 22, 22)
        layout.setSpacing(14)

        cs_info = CHARSET_REGISTRY.get(self.charset_key, {})
        cs_display = cs_info.get('display_name', self.charset_key)

        disp = self.char_str if (self.char_str and self.code_val >= 32 and self.code_val != 127) else "•"

        # Overview Note Banner
        overview_frame = QFrame()
        if self.is_dark:
            self.setStyleSheet("background-color: #0E0F14; color: #E2E8F0;")
            overview_frame.setStyleSheet("""
                QFrame {
                    background-color: #0F1E36;
                    border: 1px solid #1E3A8A;
                    border-radius: 6px;
                    padding: 8px 14px;
                }
            """)
            ov_text_color = "#38BDF8"
        else:
            self.setStyleSheet("background-color: #F8FAFC; color: #0F172A;")
            overview_frame.setStyleSheet("""
                QFrame {
                    background-color: #E0F2FE;
                    border: 1.5px solid #7DD3FC;
                    border-radius: 6px;
                    padding: 8px 14px;
                }
            """)
            ov_text_color = "#0369A1"

        ov_layout = QVBoxLayout(overview_frame)
        ov_layout.setContentsMargins(4, 4, 4, 4)

        overview_text = f"In the {self.charset_key} ({cs_display}) character set, ASCII code {self.code_val} is represented by character '{disp}' ({self.desc_str})."
        overview_lbl = QLabel(overview_text)
        overview_lbl.setWordWrap(True)
        overview_lbl.setStyleSheet(f"font-size: 13px; font-style: italic; color: {ov_text_color}; line-height: 1.3;")
        ov_layout.addWidget(overview_lbl)
        layout.addWidget(overview_frame)

        # Large Character Preview Box
        preview_frame = QFrame()
        if self.is_dark:
            preview_frame.setStyleSheet("""
                QFrame {
                    background-color: #12141D;
                    border: 1.5px solid #3B82F6;
                    border-radius: 8px;
                    padding: 12px;
                }
            """)
            glyph_color = "#38BDF8"
            desc_color = "#E2E8F0"
        else:
            preview_frame.setStyleSheet("""
                QFrame {
                    background-color: #FFFFFF;
                    border: 2px solid #0284C7;
                    border-radius: 8px;
                    padding: 12px;
                }
            """)
            glyph_color = "#0284C7"
            desc_color = "#0F172A"

        pf_layout = QVBoxLayout(preview_frame)
        pf_layout.setAlignment(Qt.AlignCenter)
        pf_layout.setSpacing(6)

        preview_lbl = QLabel(disp)
        preview_lbl.setStyleSheet(f"font-size: 46px; font-weight: bold; color: {glyph_color};")
        preview_lbl.setAlignment(Qt.AlignCenter)
        pf_layout.addWidget(preview_lbl)

        desc_lbl = QLabel(self.desc_str)
        desc_lbl.setWordWrap(True)
        desc_lbl.setAlignment(Qt.AlignCenter)
        desc_lbl.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {desc_color}; padding: 2px 8px;")
        pf_layout.addWidget(desc_lbl)

        layout.addWidget(preview_frame)

        # Metadata Grid
        grid = QGridLayout()
        grid.setSpacing(10)
        grid.setContentsMargins(4, 4, 4, 4)

        char_obj, html_num, html_name, _ = decode_code_point(self.code_val, self.charset_key)

        meta = [
            ("Decimal Code:", str(self.code_val)),
            ("Octal Code:", f"{self.code_val:03o}"),
            ("Hexadecimal Code:", f"0x{self.code_val:02X}"),
            ("Binary Code:", f"{self.code_val:08b}"),
            ("Symbol / Char:", disp),
            ("HTML Number:", html_num),
            ("HTML Name:", html_name),
            ("C Escape Code:", f"\\x{self.code_val:02x}"),
            ("URL Percent Code:", f"%{self.code_val:02X}")
        ]

        lbl_fg = "#94A3B8" if self.is_dark else "#475569"
        val_fg = "#F1F5F9" if self.is_dark else "#0F172A"

        for r, (lbl_t, val_t) in enumerate(meta):
            lbl = QLabel(lbl_t)
            lbl.setStyleSheet(f"font-weight: bold; color: {lbl_fg}; font-size: 13px;")
            grid.addWidget(lbl, r, 0)

            val = QLabel(val_t)
            val.setStyleSheet(f"color: {val_fg}; font-family: 'Consolas', monospace; font-size: 13px; font-weight: 500;")
            grid.addWidget(val, r, 1)

            btn = QPushButton("Copy")
            btn.setCursor(Qt.PointingHandCursor)
            if self.is_dark:
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: #1E2230;
                        color: #CBD5E1;
                        border: 1px solid #2E3448;
                        border-radius: 4px;
                        padding: 4px 12px;
                        font-size: 12px;
                        font-weight: 600;
                    }
                    QPushButton:hover {
                        background-color: #2E3448;
                        color: #FFFFFF;
                    }
                """)
            else:
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: #FFFFFF;
                        color: #1E293B;
                        border: 1.5px solid #CBD5E1;
                        border-radius: 4px;
                        padding: 4px 12px;
                        font-size: 12px;
                        font-weight: 600;
                    }
                    QPushButton:hover {
                        background-color: #E2E8F0;
                        color: #0F172A;
                    }
                """)
            btn.clicked.connect(lambda checked, text=val_t, b=btn: self._copy(text, b))
            grid.addWidget(btn, r, 2)

        layout.addLayout(grid)

        # Close button
        close_btn = QPushButton("Close")
        close_btn.setCursor(Qt.PointingHandCursor)
        if self.is_dark:
            close_btn.setStyleSheet("""
                QPushButton {
                    background-color: #3B82F6;
                    color: #FFFFFF;
                    font-weight: bold;
                    font-size: 13px;
                    border: none;
                    border-radius: 5px;
                    padding: 8px 26px;
                }
                QPushButton:hover {
                    background-color: #2563EB;
                }
            """)
        else:
            close_btn.setStyleSheet("""
                QPushButton {
                    background-color: #0284C7;
                    color: #FFFFFF;
                    font-weight: bold;
                    font-size: 13px;
                    border: none;
                    border-radius: 5px;
                    padding: 8px 26px;
                }
                QPushButton:hover {
                    background-color: #0369A1;
                }
            """)
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn, alignment=Qt.AlignCenter)

    def _copy(self, text, btn=None):
        QApplication.clipboard().setText(text)
        if btn is not None:
            btn.setText("Copied!")
            if not hasattr(btn, "_reset_timer"):
                btn._reset_timer = QTimer(btn)
                btn._reset_timer.setSingleShot(True)
                btn._reset_timer.timeout.connect(lambda b=btn: b.setText("Copy"))
            btn._reset_timer.start(2000)


class PySideEncodingViewer(QDialog):
    """Main Encoding & ASCII Table Viewer Window in PySide6 with 8-column layout and full Light/Dark support."""
    def __init__(self, is_dark: bool = True, parent=None):
        super().__init__(parent)
        self.is_dark = is_dark
        self.setWindowTitle("ASCII & Extended Character Table Viewer")
        self.resize(1020, 700)
        self.setup_ui()
        self.apply_theme()
        self.populate_table()

    def setup_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(18, 18, 18, 18)
        self.main_layout.setSpacing(12)

        # Top Control Bar
        bar = QHBoxLayout()
        bar.setSpacing(12)

        self.cs_lbl = QLabel("Character Set:")
        self.cs_lbl.setStyleSheet("font-weight: bold; font-size: 14px;")
        bar.addWidget(self.cs_lbl)

        self.charset_combo = QComboBox()
        for k, v in CHARSET_REGISTRY.items():
            self.charset_combo.addItem(v["display_name"], k)
        self.charset_combo.setCurrentIndex(0) # Default to Windows-1252 for full 0-255 coverage
        self.charset_combo.currentIndexChanged.connect(self.populate_table)
        bar.addWidget(self.charset_combo, 3)

        self.search_lbl = QLabel("Search:")
        self.search_lbl.setStyleSheet("font-weight: bold; font-size: 14px;")
        bar.addWidget(self.search_lbl)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Filter by DEC, OCT, HEX, Binary, Symbol, HTML, or Name...")
        self.search_edit.textChanged.connect(self.filter_table)
        bar.addWidget(self.search_edit, 3)

        self.main_layout.addLayout(bar)

        # Dynamic Explanatory Note Banner for Selected Charset
        self.note_frame = QFrame()
        self.note_frame.setObjectName("NoteFrame")
        note_layout = QVBoxLayout(self.note_frame)
        note_layout.setContentsMargins(4, 4, 4, 4)

        self.note_lbl = QLabel("")
        self.note_lbl.setObjectName("NoteLabel")
        self.note_lbl.setWordWrap(True)
        note_layout.addWidget(self.note_lbl)
        self.main_layout.addWidget(self.note_frame)

        # Table Widget with 8 Columns and Vibrant Headers
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "DEC", "OCT", "HEX", "Binary", "Symbol", "HTML Number", "HTML Name", "Description"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)

        # Specific column widths
        self.table.setColumnWidth(0, 70)   # DEC
        self.table.setColumnWidth(1, 65)   # OCT
        self.table.setColumnWidth(2, 75)   # HEX
        self.table.setColumnWidth(3, 105)  # Binary
        self.table.setColumnWidth(4, 90)   # Symbol
        self.table.setColumnWidth(5, 120)  # HTML Number
        self.table.setColumnWidth(6, 120)  # HTML Name

        self.table.cellDoubleClicked.connect(self.on_cell_double_clicked)
        self.main_layout.addWidget(self.table)

        # Footer instructions
        self.footer_lbl = QLabel("💡 Tip: Double-click any row to open the in-depth Character Inspector with one-click copy shortcuts.")
        self.main_layout.addWidget(self.footer_lbl)

    def apply_theme(self):
        if self.is_dark:
            self.setStyleSheet("background-color: #0E0F14; color: #E2E8F0; font-size: 14px;")
            self.cs_lbl.setStyleSheet("color: #E2E8F0; font-weight: bold; font-size: 14px;")
            self.search_lbl.setStyleSheet("color: #E2E8F0; font-weight: bold; font-size: 14px;")
            self.charset_combo.setStyleSheet("""
                QComboBox {
                    background-color: #1E2230;
                    color: #F1F5F9;
                    border: 1px solid #2E3448;
                    border-radius: 6px;
                    padding: 6px 12px;
                    font-size: 14px;
                }
                QComboBox QAbstractItemView {
                    background-color: #12141D;
                    color: #F1F5F9;
                    border: 1px solid #2E3448;
                    selection-background-color: #3B82F6;
                    selection-color: #FFFFFF;
                }
            """)
            self.search_edit.setStyleSheet("""
                QLineEdit {
                    background-color: #12141D;
                    color: #F1F5F9;
                    border: 1px solid #2E3448;
                    border-radius: 6px;
                    padding: 6px 12px;
                    font-size: 14px;
                }
                QLineEdit:focus {
                    border: 1.5px solid #38BDF8;
                }
            """)
            self.note_frame.setStyleSheet("""
                QFrame#NoteFrame {
                    background-color: #0F1E36;
                    border: 1px solid #1E3A8A;
                    border-radius: 6px;
                    padding: 8px 14px;
                }
            """)
            self.note_lbl.setStyleSheet("font-size: 13px; font-style: italic; color: #38BDF8; line-height: 1.3;")
            self.table.setStyleSheet("""
                QTableWidget {
                    background-color: #0A0B10;
                    color: #F1F5F9;
                    gridline-color: #1E2230;
                    border: 1px solid #1E2230;
                    border-radius: 6px;
                    font-family: 'Consolas', 'JetBrains Mono', monospace;
                    font-size: 14px;
                }
                QHeaderView::section {
                    background-color: #1E2230;
                    color: #38BDF8;
                    font-weight: bold;
                    font-size: 14px;
                    border: 1px solid #2E3448;
                    padding: 7px 10px;
                }
                QTableWidget::item {
                    padding: 4px;
                }
                QTableWidget::item:selected {
                    background-color: #1E3A8A;
                    color: #FFFFFF;
                }
            """)
            self.footer_lbl.setStyleSheet("color: #94A3B8; font-size: 13px;")
        else:
            self.setStyleSheet("background-color: #F8FAFC; color: #0F172A; font-size: 14px;")
            self.cs_lbl.setStyleSheet("color: #0F172A; font-weight: bold; font-size: 14px;")
            self.search_lbl.setStyleSheet("color: #0F172A; font-weight: bold; font-size: 14px;")
            self.charset_combo.setStyleSheet("""
                QComboBox {
                    background-color: #FFFFFF;
                    color: #0F172A;
                    border: 1.5px solid #CBD5E1;
                    border-radius: 6px;
                    padding: 6px 12px;
                    font-size: 14px;
                }
                QComboBox QAbstractItemView {
                    background-color: #FFFFFF;
                    color: #0F172A;
                    border: 1px solid #CBD5E1;
                    selection-background-color: #0284C7;
                    selection-color: #FFFFFF;
                }
            """)
            self.search_edit.setStyleSheet("""
                QLineEdit {
                    background-color: #FFFFFF;
                    color: #0F172A;
                    border: 1.5px solid #CBD5E1;
                    border-radius: 6px;
                    padding: 6px 12px;
                    font-size: 14px;
                }
                QLineEdit:focus {
                    border: 1.5px solid #0284C7;
                }
            """)
            self.note_frame.setStyleSheet("""
                QFrame#NoteFrame {
                    background-color: #E0F2FE;
                    border: 1.5px solid #7DD3FC;
                    border-radius: 6px;
                    padding: 8px 14px;
                }
            """)
            self.note_lbl.setStyleSheet("font-size: 13px; font-style: italic; color: #0369A1; line-height: 1.3;")
            self.table.setStyleSheet("""
                QTableWidget {
                    background-color: #FFFFFF;
                    color: #0F172A;
                    gridline-color: #E2E8F0;
                    border: 1.5px solid #CBD5E1;
                    border-radius: 6px;
                    font-family: 'Consolas', 'JetBrains Mono', monospace;
                    font-size: 14px;
                }
                QHeaderView::section {
                    background-color: #0B4F9C;
                    color: #FFFFFF;
                    font-weight: bold;
                    font-size: 14px;
                    border: 1px solid #08386F;
                    padding: 7px 10px;
                }
                QTableWidget::item {
                    padding: 4px;
                }
                QTableWidget::item:selected {
                    background-color: #BFDBFE;
                    color: #1E3A8A;
                }
            """)
            self.footer_lbl.setStyleSheet("color: #475569; font-size: 13px; font-weight: 500;")

    def populate_table(self):
        cs_key = self.charset_combo.currentData() or "CP1252"
        cs_info = CHARSET_REGISTRY.get(cs_key, {})

        # Update note banner
        note_text = cs_info.get("extended_note", "")
        self.note_lbl.setText(f"ℹ️ {note_text}")

        self.table.setRowCount(256)

        for code in range(256):
            char, html_num, html_name, desc = decode_code_point(code, cs_key)

            dec_str = str(code)
            oct_str = f"{code:03o}"
            hex_str = f"0x{code:02X}"
            bin_str = f"{code:08b}"
            sym_str = char
            html_num_str = html_num
            html_name_str = html_name
            desc_str = desc

            items = [
                QTableWidgetItem(dec_str),
                QTableWidgetItem(oct_str),
                QTableWidgetItem(hex_str),
                QTableWidgetItem(bin_str),
                QTableWidgetItem(sym_str),
                QTableWidgetItem(html_num_str),
                QTableWidgetItem(html_name_str),
                QTableWidgetItem(desc_str)
            ]

            # Center align columns 0 to 6
            for i in range(7):
                items[i].setTextAlignment(Qt.AlignCenter)

            # Style character symbol column
            items[4].setFont(QFont("Segoe UI", 13, QFont.Bold))

            for col, item in enumerate(items):
                self.table.setItem(code, col, item)

        self.filter_table()

    def filter_table(self):
        query = self.search_edit.text().strip().lower()
        for r in range(self.table.rowCount()):
            if not query:
                self.table.setRowHidden(r, False)
                continue

            match = False
            for c in range(self.table.columnCount()):
                item = self.table.item(r, c)
                if item and query in item.text().lower():
                    match = True
                    break
            self.table.setRowHidden(r, not match)

    def on_cell_double_clicked(self, row, col):
        dec_item = self.table.item(row, 0)
        char_item = self.table.item(row, 4)
        desc_item = self.table.item(row, 7)
        if not dec_item:
            return
        code_val = int(dec_item.text())
        char_str = char_item.text() if char_item else ""
        desc_str = desc_item.text() if desc_item else ""
        cs_key = self.charset_combo.currentData() or "CP1252"

        dialog = CharacterInspectorDialog(code_val, char_str, desc_str, cs_key, is_dark=self.is_dark, parent=self)
        dialog.exec()
