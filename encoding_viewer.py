import html, html.entities, os, sys, urllib.parse, unicodedata
import tkinter as tk
from tkinter import ttk, messagebox

def get_asset_path(filename):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, filename)
    return os.path.join(os.path.abspath('.'), filename)

class ToolTip:
    """Floating hover tooltip widget with 1-second hover delay and motion reset."""
    def __init__(self, widget, delay_ms=1000):
        self.widget = widget
        self.delay_ms = delay_ms
        self.tipwindow = None
        self.scheduled_id = None
        self.last_item = None
        self.pending_text = ""
        self.pending_x = 0
        self.pending_y = 0

    def schedule_hover(self, text, x, y, item_id):
        self.hidetip()
        if not item_id or not text:
            return
        self.last_item = item_id
        self.pending_text = text
        self.pending_x = x
        self.pending_y = y
        self.scheduled_id = self.widget.after(self.delay_ms, self._trigger_show)

    def _trigger_show(self):
        self.scheduled_id = None
        if not self.pending_text or self.tipwindow:
            return
        self.tipwindow = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(1)
        tw.wm_geometry('+%d+%d' % (self.pending_x + 15, self.pending_y + 15))
        label = tk.Label(tw, text=self.pending_text, justify='left', bg='#FFFFE1', fg='#000000', relief='solid', borderwidth=1, font=('Segoe UI', 9, 'normal'), padx=8, pady=4)
        label.pack()

    def hidetip(self):
        if self.scheduled_id:
            try:
                self.widget.after_cancel(self.scheduled_id)
            except Exception:
                pass
            self.scheduled_id = None
        if self.tipwindow:
            try:
                self.tipwindow.destroy()
            except Exception:
                pass
            self.tipwindow = None
        self.last_item = None

NAMED_HTML_ENTITIES = {
    33: '&excl;', 34: '&quot;', 35: '&num;', 36: '&dollar;', 37: '&percent;',
    38: '&amp;', 39: '&apos;', 40: '&lpar;', 41: '&rpar;', 42: '&ast;',
    43: '&plus;', 44: '&comma;', 45: '&period;', 47: '&sol;', 58: '&colon;',
    59: '&semi;', 60: '&lt;', 61: '&equals;', 62: '&gt;', 63: '&quest;',
    64: '&commat;', 91: '&lsqb;', 92: '&bsol;', 93: '&rsqb;', 94: '&hat;',
    95: '&lowbar;', 96: '&grave;', 123: '&lcub;', 124: '&verbar;', 125: '&rcub;',
    126: '&tilde;'
}

CHARSET_REGISTRY = {
    'ASCII': {'display_name': 'ASCII (Standard 7-bit / English)', 'codec': 'ascii', 'extended_note': 'Standard 7-bit American National Standard Code for Information Interchange (ANSI X3.4-1986 / ISO 646) defining code points 0 through 127.'},
    'CP437': {'display_name': 'CP437 (Code Page 437 - MS-DOS Western Europe)', 'codec': 'cp437', 'extended_note': 'Extended Code Page 437 Range (0x80-0xFF): Original IBM PC hardware character encoding (OEM 437 / MS-DOS Latin US) featuring accented Latin letters, graphic box-drawing border characters, and mathematical symbols.'},
    'CP1250': {'display_name': 'Windows-1250 (Central Europe)', 'codec': 'cp1250', 'extended_note': 'Extended Windows-1250 Range (0x80-0xFF): 8-bit single-byte character encoding introduced by Microsoft for Central and Eastern European languages based on ISO-8859-2.'},
    'CP1251': {'display_name': 'Windows-1251 (Cyrillic)', 'codec': 'cp1251', 'extended_note': 'Extended Windows-1251 Range (0x80-0xFF): 8-bit single-byte character encoding introduced by Microsoft for Cyrillic script languages based on ISO-8859-5.'},
    'CP1252': {'display_name': 'Windows-1252 (Western Europe)', 'codec': 'cp1252', 'extended_note': 'Extended Windows-1252 Range (0x80-0xFF): 8-bit single-byte character encoding widely used in Western European languages. Superset of ISO-8859-1 (ISO Latin-1) that places displayable typographic symbols into the 128-159 range.'},
    'CP1253': {'display_name': 'Windows-1253 (Greek)', 'codec': 'cp1253', 'extended_note': 'Extended Windows-1253 Range (0x80-0xFF): Single-byte code page introduced by Microsoft for modern Greek script, based on ISO-8859-7.'},
    'CP1254': {'display_name': 'Windows-1254 (Turkish)', 'codec': 'cp1254', 'extended_note': 'Extended Windows-1254 Range (0x80-0xFF): Single-byte code page introduced by Microsoft for Turkish script, based on ISO-8859-9.'},
    'CP1255': {'display_name': 'Windows-1255 (Hebrew)', 'codec': 'cp1255', 'extended_note': 'Extended Windows-1255 Range (0x80-0xFF): Single-byte code page designed for Hebrew script, based on ISO-8859-8.'},
    'CP1256': {'display_name': 'Windows-1256 (Arabic)', 'codec': 'cp1256', 'extended_note': 'Extended Windows-1256 Range (0x80-0xFF): Single-byte code page designed for Arabic script.'},
    'CP1257': {'display_name': 'Windows-1257 (Baltic Rim)', 'codec': 'cp1257', 'extended_note': 'Extended Windows-1257 Range (0x80-0xFF): Single-byte code page designed for Baltic languages.'},
    'CP1258': {'display_name': 'Windows-1258 (Vietnam)', 'codec': 'cp1258', 'extended_note': 'Extended Windows-1258 Range (0x80-0xFF): Single-byte code page designed for Vietnamese language with tone marks.'},
    'ISO-8859-1': {'display_name': 'ISO-8859-1 (Latin-1 / Western Europe)', 'codec': 'iso-8859-1', 'extended_note': 'Extended ISO-8859-1 Range (0x80-0xFF): ISO specification for Western European languages.'},
    'ISO-8859-2': {'display_name': 'ISO-8859-2 (Latin-2 / Central Europe)', 'codec': 'iso-8859-2', 'extended_note': 'Extended ISO-8859-2 Range (0x80-0xFF): ISO specification for Central European languages.'},
    'ISO-8859-3': {'display_name': 'ISO-8859-3 (Latin-3 / South Europe)', 'codec': 'iso-8859-3', 'extended_note': 'Extended ISO-8859-3 Range (0x80-0xFF): ISO specification for Southern European languages.'},
    'ISO-8859-4': {'display_name': 'ISO-8859-4 (Latin-4 / North Europe)', 'codec': 'iso-8859-4', 'extended_note': 'Extended ISO-8859-4 Range (0x80-0xFF): ISO specification for Northern European languages.'},
    'ISO-8859-5': {'display_name': 'ISO-8859-5 (Latin/Cyrillic)', 'codec': 'iso-8859-5', 'extended_note': 'Extended ISO-8859-5 Range (0x80-0xFF): ISO specification for Cyrillic scripts.'},
    'ISO-8859-6': {'display_name': 'ISO-8859-6 (Latin/Arabic)', 'codec': 'iso-8859-6', 'extended_note': 'Extended ISO-8859-6 Range (0x80-0xFF): ISO specification for Arabic script.'},
    'ISO-8859-7': {'display_name': 'ISO-8859-7 (Latin/Greek)', 'codec': 'iso-8859-7', 'extended_note': 'Extended ISO-8859-7 Range (0x80-0xFF): ISO specification for modern Greek language.'},
    'ISO-8859-8': {'display_name': 'ISO-8859-8 (Latin/Hebrew)', 'codec': 'iso-8859-8', 'extended_note': 'Extended ISO-8859-8 Range (0x80-0xFF): ISO specification for Hebrew script.'},
    'ISO-8859-9': {'display_name': 'ISO-8859-9 (Latin-5 / Turkish)', 'codec': 'iso-8859-9', 'extended_note': 'Extended ISO-8859-9 Range (0x80-0xFF): ISO specification for Turkish language.'},
    'ISO-8859-10': {'display_name': 'ISO-8859-10 (Latin-6 / Nordic)', 'codec': 'iso-8859-10', 'extended_note': 'Extended ISO-8859-10 Range (0x80-0xFF): ISO specification for Nordic languages.'},
    'ISO-8859-11': {'display_name': 'ISO-8859-11 (Latin/Thai)', 'codec': 'iso-8859-11', 'extended_note': 'Extended ISO-8859-11 Range (0x80-0xFF): ISO specification for Thai script.'}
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

def get_charset_names(): return list(CHARSET_REGISTRY.keys())
def get_charset_display_name(code): return CHARSET_REGISTRY.get(code, {}).get('display_name', code)

def get_character(charset_code, code_point):
    if not (0 <= code_point <= 255): return ('?', '&#%d;' % code_point, '-', 'Out of range')
    if code_point in CONTROL_CHARS: symbol, desc = CONTROL_CHARS[code_point]; return (symbol, '&#%d;' % code_point, '-', desc)
    if code_point == 32: return ('SP', '&#32;', '&nbsp;', 'Space')
    codec = CHARSET_REGISTRY.get(charset_code, {}).get('codec', 'ascii')
    try: char_obj = bytes([code_point]).decode(codec)
    except Exception: return ('Unused', '&#%d;' % code_point, '-', 'Unused')
    if ord(char_obj) < 32 or unicodedata.category(char_obj) in ('Cc', 'Cs', 'Cn'): return ('Unused', '&#%d;' % code_point, '-', 'Unused')
    try: desc = unicodedata.name(char_obj, 'Undefined Character').title()
    except Exception: desc = 'Extended Character'
    html_num = '&#%d;' % code_point
    cp_val = ord(char_obj)
    if cp_val in NAMED_HTML_ENTITIES: html_name = NAMED_HTML_ENTITIES[cp_val]
    elif cp_val in html.entities.codepoint2name: html_name = '&%s;' % html.entities.codepoint2name[cp_val]
    else: html_name = '-'
    return (char_obj, html_num, html_name, desc)

def get_full_table(charset_code):
    rows = []
    for i in range(256):
        sym, hnum, hname, desc = get_character(charset_code, i)
        range_type = 'unused' if sym == 'Unused' else ('control' if i < 32 or i == 127 else ('printable' if i < 128 else 'extended'))
        rows.append({'dec': str(i), 'oct': '%03o' % i, 'hex': '%02X' % i, 'bin': f'{i:08b}', 'sym': sym, 'hnum': hnum, 'hname': hname, 'desc': desc, 'range_type': range_type})
    return rows

def compare_charsets(charset1, charset2):
    diffs = []
    for i in range(128, 256):
        sym1, _, _, desc1 = get_character(charset1, i)
        sym2, _, _, desc2 = get_character(charset2, i)
        if sym1 != sym2 or desc1 != desc2: diffs.append({'dec': str(i), 'hex': '%02X' % i, 'sym1': sym1, 'desc1': desc1, 'sym2': sym2, 'desc2': desc2})
    return diffs

class CharacterDetailWindow(tk.Toplevel):
    def __init__(self, parent, code_point, source_charset='CP1252', dark_mode=False):
        super().__init__(parent)
        self.code_point = code_point
        self.source_charset = source_charset
        self.dark_mode = dark_mode
        self.title('ASCII Code Info - Code %d' % code_point)
        self.geometry('940x720')
        self.minsize(780, 540)
        icon_path = get_asset_path('ASCII_to_HEX.ico')
        if os.path.exists(icon_path):
            try: self.iconbitmap(icon_path)
            except Exception: pass
        self.setup_ui()
        self.apply_theme()

    def setup_ui(self):
        main_frame = tk.Frame(self, padx=18, pady=14)
        main_frame.pack(fill='both', expand=True)
        sym, hnum, hname, desc = get_character(self.source_charset, self.code_point)
        cs_display = get_charset_display_name(self.source_charset)
        header_lbl = tk.Label(main_frame, text='ASCII Code %d' % self.code_point, font=('Segoe UI', 18, 'bold'), anchor='w')
        header_lbl.pack(fill='x', pady=(0, 4))
        overview_str = "In the " + str(self.source_charset) + " (" + str(cs_display) + ") character set, ASCII code " + str(self.code_point) + " is represented by character '" + str(sym) + "' (" + str(desc) + ")."
        overview_lbl = tk.Label(main_frame, text=overview_str, font=('Segoe UI', 10, 'italic'), bg='#E1F5FE', fg='#0277BD', anchor='w', justify='left', padx=12, pady=8)
        overview_lbl.pack(fill='x', pady=(0, 14))
        props_frame = tk.LabelFrame(main_frame, text='Character Properties (Selectable & Copyable)', padx=12, pady=10, font=('Segoe UI', 10, 'bold'))
        props_frame.pack(fill='x', pady=(0, 14))
        category = 'ASCII Control Characters' if (self.code_point < 32 or self.code_point == 127) else 'ASCII Printable Characters' if self.code_point < 128 else 'Extended ASCII Codes'
        try:
            codec = CHARSET_REGISTRY.get(self.source_charset, {}).get('codec', 'ascii')
            b_val = bytes([self.code_point])
            char_obj = b_val.decode(codec, errors='ignore')
            u_code = 'U+%04X' % ord(char_obj) if char_obj else 'N/A'
            url_enc = urllib.parse.quote(char_obj) if char_obj else '%%%02X' % self.code_point
            qp_enc = '=%02X' % self.code_point
        except Exception:
            u_code = 'N/A'
            url_enc = '%%%02X' % self.code_point
            qp_enc = '=%02X' % self.code_point
        props = [('ASCII Character / Symbol', sym), ('Decimal Code', str(self.code_point)), ('Octal Code', '%03o' % self.code_point), ('Hexadecimal Code', '%02X' % self.code_point), ('Binary Code', f'{self.code_point:08b}'), ('HTML Number', hnum), ('HTML Entity Name', hname), ('Description', desc), ('Category', category), ('Unicode Mapping', u_code), ('URL Escape Code', url_enc), ('Quoted-Printable', qp_enc)]
        bg_entry = '#1E1E1E' if self.dark_mode else '#F5F5F5'
        fg_entry = '#80DEEA' if self.dark_mode else '#1565C0'
        for i, (k, v) in enumerate(props):
            r = i // 2; c = (i % 2) * 2
            tk.Label(props_frame, text='%s:' % k, font=('Segoe UI', 9, 'bold')).grid(row=r, column=c, sticky='w', padx=(6, 4), pady=3)
            val_entry = tk.Entry(props_frame, font=('Segoe UI', 9, 'bold'), fg=fg_entry, bg=bg_entry, relief='flat', bd=0, highlightthickness=0, width=28)
            val_entry.insert(0, str(v))
            val_entry.configure(state='readonly')
            val_entry.grid(row=r, column=c+1, sticky='w', padx=(0, 14), pady=3)
        cmp_frame = tk.LabelFrame(main_frame, text='ASCII Code %d in Other Character Sets' % self.code_point, padx=10, pady=8, font=('Segoe UI', 10, 'bold'))
        cmp_frame.pack(fill='both', expand=True)
        cols = ('cs', 'sym', 'desc')
        tree = ttk.Treeview(cmp_frame, columns=cols, show='headings', selectmode='browse')
        tree.heading('cs', text='Character Set', anchor='w')
        tree.heading('sym', text='Symbol / Char', anchor='center')
        tree.heading('desc', text='Name / Description', anchor='w')
        tree.column('cs', width=240, anchor='w')
        tree.column('sym', width=110, anchor='center')
        tree.column('desc', width=420, anchor='w')
        scroll = ttk.Scrollbar(cmp_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y')
        tree.pack(side='left', fill='both', expand=True)
        for cs_code in get_charset_names():
            s, _, _, d = get_character(cs_code, self.code_point)
            tree.insert('', 'end', values=(CHARSET_REGISTRY[cs_code]['display_name'], s, d))

    def apply_theme(self):
        self.configure(bg='#121212' if self.dark_mode else '#F5F5F5')

class EncodingTableViewerWindow(tk.Toplevel):
    def __init__(self, parent=None, dark_mode=False):
        super().__init__(parent)
        self.title('ASCII Table & Character Encoding Standards')
        self.geometry('1260x760')
        self.minsize(1000, 600)
        self.dark_mode = dark_mode
        self.tooltip = ToolTip(self)
        icon_path = get_asset_path('ASCII_to_HEX.ico')
        if os.path.exists(icon_path):
            try: self.iconbitmap(icon_path)
            except Exception: pass
        self._configure_pdf_table_style()
        self.setup_ui()
        self.apply_theme()

    def _configure_pdf_table_style(self):
        style = ttk.Style()
        try: style.theme_use('clam')
        except Exception: pass
        style.configure('PDF.Treeview.Heading', font=('Segoe UI', 10, 'bold'), background='#0B4F9C', foreground='#FFFFFF', relief='flat', padding=6)
        style.map('PDF.Treeview.Heading', background=[('active', '#0A4384')])
        style.configure('PDF.Treeview', font=('Segoe UI', 10), rowheight=28, background='#FFFFFF', fieldbackground='#FFFFFF', gridlines=True)

    def setup_ui(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=(10, 0))
        self.tab1 = ttk.Frame(self.notebook)
        self.tab2 = ttk.Frame(self.notebook)
        self.notebook.add(self.tab1, text=' Single Charset Viewer ')
        self.notebook.add(self.tab2, text=' Compare Charsets ')
        self._setup_tab1()
        self._setup_tab2()
        self.status_bar = tk.Label(self, text='Ready | Double-click any row to view complete character details & cross-charset mappings', bd=1, relief='sunken', anchor='w', font=('Segoe UI', 9), padx=10, pady=4)
        self.status_bar.pack(side='bottom', fill='x')

    def _setup_tab1(self):
        sel_frame = ttk.Frame(self.tab1, padding=10)
        sel_frame.pack(fill='x')
        ttk.Label(sel_frame, text='Select Charset:', font=('Segoe UI', 10, 'bold')).pack(side='left', padx=(0, 8))
        self.t1_cs_var = tk.StringVar(value='CP1252')
        self.t1_combo = ttk.Combobox(sel_frame, textvariable=self.t1_cs_var, values=['%s - %s' % (code, CHARSET_REGISTRY[code]['display_name']) for code in get_charset_names()], width=45, state='readonly')
        self.t1_combo.pack(side='left', padx=(0, 15))
        self.t1_combo.bind('<<ComboboxSelected>>', self._on_t1_charset_selected)
        self.t1_note_frame = ttk.Frame(self.tab1)
        self.t1_note_frame.pack(fill='x', padx=10, pady=(0, 5))
        self.t1_note_lbl = tk.Label(self.t1_note_frame, text='', font=('Segoe UI', 9, 'italic'), bg='#E1F5FE', fg='#0277BD', anchor='w', justify='left', padx=10, pady=6)
        self.t1_note_lbl.pack(fill='x', expand=True)
        self.t1_note_frame.bind('<Configure>', self._on_note_frame_configure)
        table_frame = ttk.Frame(self.tab1, padding=(10, 0, 10, 10))
        table_frame.pack(fill='both', expand=True)
        cols = ('dec', 'oct', 'hex', 'bin', 'sym', 'hnum', 'hname', 'desc')
        self.t1_tree = ttk.Treeview(table_frame, columns=cols, show='headings', selectmode='browse', style='PDF.Treeview')
        self.t1_tree.heading('dec', text='DEC (Click ℹ)', anchor='center')
        self.t1_tree.heading('oct', text='OCT', anchor='center')
        self.t1_tree.heading('hex', text='HEX', anchor='center')
        self.t1_tree.heading('bin', text='BIN', anchor='center')
        self.t1_tree.heading('sym', text='Symbol / Char', anchor='center')
        self.t1_tree.heading('hnum', text='HTML Number', anchor='center')
        self.t1_tree.heading('hname', text='HTML Name', anchor='center')
        self.t1_tree.heading('desc', text='Description', anchor='w')
        self.t1_tree.column('dec', width=85, anchor='center')
        self.t1_tree.column('oct', width=55, anchor='center')
        self.t1_tree.column('hex', width=50, anchor='center')
        self.t1_tree.column('bin', width=95, anchor='center')
        self.t1_tree.column('sym', width=90, anchor='center')
        self.t1_tree.column('hnum', width=85, anchor='center')
        self.t1_tree.column('hname', width=85, anchor='center')
        self.t1_tree.column('desc', width=420, anchor='w')
        scroll = ttk.Scrollbar(table_frame, orient='vertical', command=self.t1_tree.yview)
        self.t1_tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y')
        self.t1_tree.pack(side='left', fill='both', expand=True)
        self.t1_tree.tag_configure('control', background='#FFFFFF', foreground='#000000')
        self.t1_tree.tag_configure('printable', background='#FFFFFF', foreground='#000000')
        self.t1_tree.tag_configure('extended', background='#FFFFFF', foreground='#0D47A1')
        self.t1_tree.tag_configure('unused', background='#EBEBEB', foreground='#000000')
        self.t1_tree.bind('<MouseWheel>', self._on_tree_scroll)
        self.t1_tree.bind('<Button-4>', self._on_tree_scroll)
        self.t1_tree.bind('<Button-5>', self._on_tree_scroll)
        self.t1_tree.bind('<Motion>', lambda e: self._on_tree_hover(e, self.t1_tree))
        self.t1_tree.bind('<Leave>', lambda e: self.tooltip.hidetip())
        self.t1_tree.bind('<Double-1>', self._open_detail_window_t1)
        self.t1_tree.bind('<Return>', self._open_detail_window_t1)
        self.t1_tree.bind('<Button-3>', lambda e: self._show_context_menu(e, self.t1_tree))
        self.t1_tree.bind('<Control-c>', lambda e: self._copy_tree_selection(self.t1_tree))
        self._populate_t1_table()

    def _on_tree_hover(self, event, tree_widget):
        item = tree_widget.identify_row(event.y)
        if not item:
            self.tooltip.hidetip()
            return
        vals = tree_widget.item(item, 'values')
        if vals:
            dec_val = vals[0]
            sym_val = vals[4] if len(vals) > 4 else ''
            tip_msg = "💡 Double-click to view complete ASCII Code Info & cross-charset mappings for Code " + str(dec_val) + " ('" + str(sym_val) + "')"
            self.tooltip.schedule_hover(tip_msg, event.x_root, event.y_root, item)
        else:
            self.tooltip.hidetip()

    def _on_tree_scroll(self, event):
        self.tooltip.hidetip()
        if event.num == 4: self.t1_tree.yview_scroll(-2, 'units')
        elif event.num == 5: self.t1_tree.yview_scroll(2, 'units')
        else: self.t1_tree.yview_scroll(int(-1 * (event.delta / 120)), 'units')
        return 'break'

    def _on_note_frame_configure(self, event):
        if event.width > 50: self.t1_note_lbl.configure(wraplength=event.width - 25)

    def _on_t1_charset_selected(self, event=None): self._populate_t1_table()

    def _populate_t1_table(self):
        selected_raw = self.t1_cs_var.get()
        cs_code = selected_raw.split(' - ')[0].strip()
        meta = CHARSET_REGISTRY.get(cs_code, {})
        ext_note = meta.get('extended_note', '')
        banner_text = ('📌 ASCII Control Characters (0-31): Standard non-printable execution signals (ANSI X3.4-1986 / ISO 646).\n📌 ASCII Printable Characters (32-127): Common across all 8-bit standards (letters, digits, punctuation). Code 127 is DEL.\n📌 ' + str(ext_note))
        self.t1_note_lbl.configure(text=banner_text)
        for item in self.t1_tree.get_children(): self.t1_tree.delete(item)
        table_data = get_full_table(cs_code)
        for row in table_data:
            self.t1_tree.insert('', 'end', values=(row['dec'], row['oct'], row['hex'], row['bin'], row['sym'], row['hnum'], row['hname'], row['desc']), tags=(row['range_type'],))
        if hasattr(self, 'status_bar'): self.status_bar.configure(text='Displaying all 256 code points for %s (%s)' % (cs_code, meta.get('display_name', '')))

    def _setup_tab2(self):
        sel_frame = ttk.Frame(self.tab2, padding=10)
        sel_frame.pack(fill='x')
        ttk.Label(sel_frame, text='Charset 1:', font=('Segoe UI', 10, 'bold')).pack(side='left', padx=(0, 5))
        self.t2_cs1_var = tk.StringVar(value='CP1252')
        combo_list = ['%s - %s' % (code, CHARSET_REGISTRY[code]['display_name']) for code in get_charset_names()]
        self.t2_combo1 = ttk.Combobox(sel_frame, textvariable=self.t2_cs1_var, values=combo_list, width=32, state='readonly')
        self.t2_combo1.pack(side='left', padx=(0, 15))
        ttk.Label(sel_frame, text='Charset 2:', font=('Segoe UI', 10, 'bold')).pack(side='left', padx=(0, 5))
        self.t2_cs2_var = tk.StringVar(value='CP1251')
        self.t2_combo2 = ttk.Combobox(sel_frame, textvariable=self.t2_cs2_var, values=combo_list, width=32, state='readonly')
        self.t2_combo2.pack(side='left', padx=(0, 15))
        btn_opts = {'relief': 'flat', 'padx': 15, 'pady': 4, 'font': ('Segoe UI', 9, 'bold'), 'cursor': 'hand2'}
        self.compare_btn = tk.Button(sel_frame, text='Compare', bg='#00838F', fg='white', command=self._populate_t2_table, **btn_opts)
        self.compare_btn.pack(side='left', padx=10)
        note_lbl = tk.Label(self.tab2, text='Note: First 128 characters (0x00-0x7F) are identical standard ASCII across all standards and are omitted from comparison.', font=('Segoe UI', 9, 'italic'), bg='#FFF9C4', fg='#5D4037', anchor='w', padx=10, pady=5)
        note_lbl.pack(fill='x', padx=10, pady=(0, 5))
        table_frame = ttk.Frame(self.tab2, padding=(10, 0, 10, 10))
        table_frame.pack(fill='both', expand=True)
        cols = ('dec', 'hex', 'sym1', 'desc1', 'sym2', 'desc2')
        self.t2_tree = ttk.Treeview(table_frame, columns=cols, show='headings', selectmode='browse', style='PDF.Treeview')
        self.t2_tree.heading('dec', text='Code (DEC)', anchor='center')
        self.t2_tree.heading('hex', text='HEX', anchor='center')
        self.t2_tree.heading('sym1', text='Char (Set 1)', anchor='center')
        self.t2_tree.heading('desc1', text='Description (Set 1)', anchor='w')
        self.t2_tree.heading('sym2', text='Char (Set 2)', anchor='center')
        self.t2_tree.heading('desc2', text='Description (Set 2)', anchor='w')
        self.t2_tree.column('dec', width=80, anchor='center')
        self.t2_tree.column('hex', width=65, anchor='center')
        self.t2_tree.column('sym1', width=90, anchor='center')
        self.t2_tree.column('desc1', width=320, anchor='w')
        self.t2_tree.column('sym2', width=90, anchor='center')
        self.t2_tree.column('desc2', width=320, anchor='w')
        scroll = ttk.Scrollbar(table_frame, orient='vertical', command=self.t2_tree.yview)
        self.t2_tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y')
        self.t2_tree.pack(side='left', fill='both', expand=True)
        self.t2_tree.bind('<Motion>', lambda e: self._on_tree_hover(e, self.t2_tree))
        self.t2_tree.bind('<Leave>', lambda e: self.tooltip.hidetip())
        self.t2_tree.bind('<Double-1>', self._open_detail_window_t2)
        self.t2_tree.bind('<Return>', self._open_detail_window_t2)
        self.t2_tree.bind('<Button-3>', lambda e: self._show_context_menu(e, self.t2_tree))
        self.t2_tree.bind('<Control-c>', lambda e: self._copy_tree_selection(self.t2_tree))
        self._populate_t2_table()

    def _populate_t2_table(self):
        cs1_code = self.t2_cs1_var.get().split(' - ')[0].strip()
        cs2_code = self.t2_cs2_var.get().split(' - ')[0].strip()
        for item in self.t2_tree.get_children(): self.t2_tree.delete(item)
        diffs = compare_charsets(cs1_code, cs2_code)
        for row in diffs:
            self.t2_tree.insert('', 'end', values=(row['dec'], row['hex'], row['sym1'], row['desc1'], row['sym2'], row['desc2']))
        if hasattr(self, 'status_bar'): self.status_bar.configure(text='Comparison: Found %d character differences between %s and %s in range 128-255.' % (len(diffs), cs1_code, cs2_code))

    def _open_detail_window_t1(self, event=None):
        self.tooltip.hidetip()
        selected = self.t1_tree.selection()
        if not selected: return
        vals = self.t1_tree.item(selected[0], 'values')
        if vals:
            dec_code = int(vals[0])
            cs_code = self.t1_cs_var.get().split(' - ')[0].strip()
            win = CharacterDetailWindow(self, code_point=dec_code, source_charset=cs_code, dark_mode=self.dark_mode)
            win.grab_set()

    def _open_detail_window_t2(self, event=None):
        self.tooltip.hidetip()
        selected = self.t2_tree.selection()
        if not selected: return
        vals = self.t2_tree.item(selected[0], 'values')
        if vals:
            dec_code = int(vals[0])
            cs_code = self.t2_cs1_var.get().split(' - ')[0].strip()
            win = CharacterDetailWindow(self, code_point=dec_code, source_charset=cs_code, dark_mode=self.dark_mode)
            win.grab_set()

    def _show_context_menu(self, event, tree_widget):
        item = tree_widget.identify_row(event.y)
        col_id = tree_widget.identify_column(event.x)
        if item:
            tree_widget.selection_set(item)
            vals = tree_widget.item(item, 'values')
            col_idx = 0
            if col_id and col_id.startswith('#'):
                try: col_idx = int(col_id.replace('#', '')) - 1
                except Exception: col_idx = 0
            cell_val = vals[col_idx] if 0 <= col_idx < len(vals) else ''
            menu = tk.Menu(self, tearoff=0)
            menu.add_command(label="Copy Cell Value ('%s')" % cell_val, command=lambda: self._copy_text(cell_val))
            menu.add_command(label='Copy Entire Row', command=lambda: self._copy_tree_selection(tree_widget))
            menu.add_separator()
            menu.add_command(label='View Character Details', command=lambda: self._trigger_detail_from_tree(tree_widget))
            menu.tk_popup(event.x_root, event.y_root)

    def _trigger_detail_from_tree(self, tree_widget):
        if tree_widget == self.t1_tree: self._open_detail_window_t1()
        else: self._open_detail_window_t2()

    def _copy_text(self, text_val):
        self.clipboard_clear()
        self.clipboard_append(str(text_val))
        messagebox.showinfo('Copied', 'Copied cell value to clipboard:\n' + str(text_val))

    def _copy_tree_selection(self, tree_widget):
        selected = tree_widget.selection()
        if selected:
            vals = tree_widget.item(selected[0], 'values')
            text_line = ' | '.join(str(v) for v in vals)
            self._copy_text(text_line)

    def apply_theme(self):
        bg_main = '#121212' if self.dark_mode else '#F5F5F5'
        fg_main = '#FFFFFF' if self.dark_mode else '#222222'
        banner_bg = '#263238' if self.dark_mode else '#E1F5FE'
        banner_fg = '#80DEEA' if self.dark_mode else '#0277BD'
        self.configure(bg=bg_main)
        self.status_bar.configure(bg='#1E1E1E' if self.dark_mode else '#E0E0E0', fg=fg_main)
        self.t1_note_lbl.configure(bg=banner_bg, fg=banner_fg)
        if self.dark_mode:
            self.t1_tree.tag_configure('control', background='#1E1E1E', foreground='#CCCCCC')
            self.t1_tree.tag_configure('printable', background='#1E1E1E', foreground='#FFFFFF')
            self.t1_tree.tag_configure('extended', background='#1E1E1E', foreground='#80DEEA')
            self.t1_tree.tag_configure('unused', background='#2D2D2D', foreground='#BBBBBB')

if __name__ == '__main__':
    root = tk.Tk()
    root.withdraw()
    win = EncodingTableViewerWindow(root)
    win.mainloop()
