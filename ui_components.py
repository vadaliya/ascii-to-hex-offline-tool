"""
UI Components for ASCII to Hex offline tool.
Contains CardFrame, SettingsPanel with responsive grid layout reflow,
and custom widget helper routines.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from config import (
    ALL_CHARSETS, CHARSET_GROUPS, HEX_FORMAT_OPTIONS,
    BYTE_SEPARATOR_OPTIONS, ODD_HEX_OPTIONS, LINE_SEPARATOR_OPTIONS
)

class SettingsPanel(tk.LabelFrame):
    """Collapsible and responsive settings panel containing conversion options."""
    def __init__(self, parent, state_vars, on_option_changed_callback=None, **kwargs):
        kwargs.setdefault("padx", 15)
        kwargs.setdefault("pady", 10)
        kwargs.setdefault("text", "⚙ Advanced Conversion Settings")
        super().__init__(parent, **kwargs)
        self.state_vars = state_vars
        self.on_changed = on_option_changed_callback
        self.is_expanded = False
        self.current_cols = 3
        self.setup_ui()

    def setup_ui(self):
        # Master container for settings sections
        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True, pady=5)

        # Section 1: Encodings & Formatting
        self.sec_format = tk.LabelFrame(self.container, text="Encoding & Formatting", padx=10, pady=8, font=("Segoe UI", 9, "bold"))
        
        # Section 2: Execution Options
        self.sec_exec = tk.LabelFrame(self.container, text="Execution Modes", padx=10, pady=8, font=("Segoe UI", 9, "bold"))

        # Section 3: Hex Decoding Rules
        self.sec_decode = tk.LabelFrame(self.container, text="Hex Decoding & Validation Rules", padx=10, pady=8, font=("Segoe UI", 9, "bold"))

        # Populate Section 1: Encoding & Formatting
        tk.Label(self.sec_format, text="Character set:", font=("Segoe UI", 9)).grid(row=0, column=0, sticky="w", padx=5, pady=4)
        self.cs_combo = ttk.Combobox(self.sec_format, textvariable=self.state_vars["charset"], values=ALL_CHARSETS, width=16, state="readonly")
        self.cs_combo.grid(row=0, column=1, sticky="ew", padx=5, pady=4)
        self.cs_combo.bind("<<ComboboxSelected>>", self._trigger_change)

        tk.Label(self.sec_format, text="Hex format:", font=("Segoe UI", 9)).grid(row=1, column=0, sticky="w", padx=5, pady=4)
        self.fmt_combo = ttk.Combobox(self.sec_format, textvariable=self.state_vars["hex_format"], values=[val for val, label in HEX_FORMAT_OPTIONS], width=16, state="readonly")
        self.fmt_combo.grid(row=1, column=1, sticky="ew", padx=5, pady=4)
        self.fmt_combo.bind("<<ComboboxSelected>>", self._trigger_change)

        tk.Label(self.sec_format, text="Letter case:", font=("Segoe UI", 9)).grid(row=2, column=0, sticky="w", padx=5, pady=4)
        self.case_combo = ttk.Combobox(self.sec_format, textvariable=self.state_vars["hex_case"], values=["uppercase", "lowercase"], width=16, state="readonly")
        self.case_combo.grid(row=2, column=1, sticky="ew", padx=5, pady=4)
        self.case_combo.bind("<<ComboboxSelected>>", self._trigger_change)

        tk.Label(self.sec_format, text="Byte separator:", font=("Segoe UI", 9)).grid(row=3, column=0, sticky="w", padx=5, pady=4)
        self.sep_combo = ttk.Combobox(self.sec_format, textvariable=self.state_vars["byte_separator"], values=[val for val, label in BYTE_SEPARATOR_OPTIONS], width=16, state="readonly")
        self.sep_combo.grid(row=3, column=1, sticky="ew", padx=5, pady=4)
        self.sep_combo.bind("<<ComboboxSelected>>", self._trigger_change)

        tk.Label(self.sec_format, text="Line separator:", font=("Segoe UI", 9)).grid(row=4, column=0, sticky="w", padx=5, pady=4)
        self.lsep_combo = ttk.Combobox(self.sec_format, textvariable=self.state_vars["line_separator"], values=LINE_SEPARATOR_OPTIONS, width=16, state="readonly")
        self.lsep_combo.grid(row=4, column=1, sticky="ew", padx=5, pady=4)
        self.lsep_combo.bind("<<ComboboxSelected>>", self._trigger_change)

        tk.Label(self.sec_format, text="Bytes per line (0=off):", font=("Segoe UI", 9)).grid(row=5, column=0, sticky="w", padx=5, pady=4)
        self.wrap_spin = tk.Spinbox(self.sec_format, from_=0, to=256, textvariable=self.state_vars["bytes_per_line"], width=6, command=self._trigger_change)
        self.wrap_spin.grid(row=5, column=1, sticky="w", padx=5, pady=4)

        self.sec_format.columnconfigure(1, weight=1)

        # Populate Section 2: Execution Options
        tk.Checkbutton(self.sec_exec, text="Live Preview (auto-convert)", variable=self.state_vars["live_preview"], command=self._trigger_change, font=("Segoe UI", 9)).pack(anchor="w", pady=3)
        tk.Checkbutton(self.sec_exec, text="Process Line by Line", variable=self.state_vars["process_line_by_line"], command=self._trigger_change, font=("Segoe UI", 9)).pack(anchor="w", pady=3)
        tk.Checkbutton(self.sec_exec, text="Insert Final Newline", variable=self.state_vars["insert_final_newline"], command=self._trigger_change, font=("Segoe UI", 9)).pack(anchor="w", pady=3)

        # Populate Section 3: Hex Decoding Rules
        tk.Checkbutton(self.sec_decode, text="Strict validation (reject invalid hex)", variable=self.state_vars["strict_validation"], command=self._trigger_change, font=("Segoe UI", 9)).grid(row=0, column=0, columnspan=2, sticky="w", pady=2)
        tk.Checkbutton(self.sec_decode, text="Accept 0x prefix", variable=self.state_vars["accept_0x_prefix"], command=self._trigger_change, font=("Segoe UI", 9)).grid(row=1, column=0, columnspan=2, sticky="w", pady=2)
        tk.Checkbutton(self.sec_decode, text=r"Accept \xHH escapes", variable=self.state_vars["accept_x_escape"], command=self._trigger_change, font=("Segoe UI", 9)).grid(row=2, column=0, columnspan=2, sticky="w", pady=2)
        tk.Checkbutton(self.sec_decode, text="Accept %HH encoding", variable=self.state_vars["accept_percent_escape"], command=self._trigger_change, font=("Segoe UI", 9)).grid(row=3, column=0, columnspan=2, sticky="w", pady=2)
        tk.Checkbutton(self.sec_decode, text="Allow separators/whitespace", variable=self.state_vars["allow_separators"], command=self._trigger_change, font=("Segoe UI", 9)).grid(row=4, column=0, columnspan=2, sticky="w", pady=2)
        tk.Checkbutton(self.sec_decode, text="Ignore non-hex characters", variable=self.state_vars["ignore_non_hex"], command=self._trigger_change, font=("Segoe UI", 9)).grid(row=5, column=0, columnspan=2, sticky="w", pady=2)

        tk.Label(self.sec_decode, text="Odd hex digits:", font=("Segoe UI", 9)).grid(row=6, column=0, sticky="w", padx=(0, 5), pady=4)
        self.odd_combo = ttk.Combobox(self.sec_decode, textvariable=self.state_vars["odd_hex_action"], values=ODD_HEX_OPTIONS, width=16, state="readonly")
        self.odd_combo.grid(row=6, column=1, sticky="ew", pady=4)
        self.odd_combo.bind("<<ComboboxSelected>>", self._trigger_change)
        self.sec_decode.columnconfigure(1, weight=1)

        # Apply initial responsive layout
        self.update_responsive_layout(1200)

    def update_responsive_layout(self, width):
        """Dynamically position section frames based on container width."""
        cols = 3 if width >= 1100 else 2 if width >= 750 else 1
        if cols == self.current_cols and hasattr(self, "_layout_applied"):
            return

        self.current_cols = cols
        self._layout_applied = True

        for child in self.container.winfo_children():
            child.grid_forget()

        if cols == 3:
            self.sec_format.grid(row=0, column=0, sticky="nsew", padx=8, pady=5)
            self.sec_exec.grid(row=0, column=1, sticky="nsew", padx=8, pady=5)
            self.sec_decode.grid(row=0, column=2, sticky="nsew", padx=8, pady=5)
            for i in range(3):
                self.container.grid_columnconfigure(i, weight=1)
        elif cols == 2:
            self.sec_format.grid(row=0, column=0, sticky="nsew", padx=8, pady=5)
            self.sec_exec.grid(row=0, column=1, sticky="nsew", padx=8, pady=5)
            self.sec_decode.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=8, pady=5)
            self.container.grid_columnconfigure(0, weight=1)
            self.container.grid_columnconfigure(1, weight=1)
            self.container.grid_columnconfigure(2, weight=0)
        else:
            self.sec_format.grid(row=0, column=0, sticky="nsew", padx=4, pady=5)
            self.sec_exec.grid(row=1, column=0, sticky="nsew", padx=4, pady=5)
            self.sec_decode.grid(row=2, column=0, sticky="nsew", padx=4, pady=5)
            self.container.grid_columnconfigure(0, weight=1)
            self.container.grid_columnconfigure(1, weight=0)
            self.container.grid_columnconfigure(2, weight=0)

    def _trigger_change(self, event=None):
        if self.on_changed:
            self.on_changed()


class CardFrame(tk.Frame):
    """Card widget for individual conversion formats."""
    def __init__(self, parent, data, on_convert=None, on_copy=None, on_clear_all=None, on_text_changed=None, get_clear_setting=None, **kwargs):
        super().__init__(parent, padx=15, pady=15, highlightthickness=1, **kwargs)
        self.data = data
        self.name = data["label"]
        self.on_convert = on_convert
        self.on_copy = on_copy
        self.on_clear_all = on_clear_all
        self.on_text_changed = on_text_changed
        self.get_clear_setting = get_clear_setting

        self.setup_ui()

    def setup_ui(self):
        self.header_row = tk.Frame(self)
        self.header_row.pack(fill="x", pady=(0, 5))

        # Format Label
        self.lbl = tk.Label(self.header_row, text=self.name, font=("Segoe UI", 13, "bold"))
        self.lbl.pack(side="left")

        # Warning indicator badge
        self.warning_badge = tk.Label(self.header_row, text="", fg="#FF1744", font=("Segoe UI", 9, "bold"))
        self.warning_badge.pack(side="left", padx=8)

        # Character / Byte Count indicator
        self.count_lbl = tk.Label(self.header_row, text="0 chars", font=("Segoe UI", 9), fg="#757575")
        self.count_lbl.pack(side="right")

        # Text input widget
        self.txt = tk.Text(self, height=16, width=35, font=("Consolas", 11), bd=0, padx=10, pady=10)
        self.txt.pack(fill="both", expand=True)

        self.txt.bind("<FocusIn>", self._handle_click_clear)
        self.txt.bind("<KeyRelease>", self._on_key_release)

        # Button row
        self.btn_row = tk.Frame(self)
        self.btn_row.pack(fill="x", pady=(10, 0))

        btn_opts = {"relief": "flat", "padx": 12, "pady": 5, "font": ("Segoe UI", 9, "bold"), "cursor": "hand2"}
        self.convert_btn = tk.Button(self.btn_row, text="CONVERT", bg="#2196F3", fg="white", command=lambda: self.on_convert(self.name), **btn_opts)
        self.convert_btn.pack(side="left", padx=3)

        self.copy_btn = tk.Button(self.btn_row, text="COPY", bg="#757575", fg="white", command=lambda: self.on_copy(self.txt), **btn_opts)
        self.copy_btn.pack(side="left", padx=3)

        self.clear_btn = tk.Button(self.btn_row, text="CLEAR", bg="#E53935", fg="white", command=self.on_clear_all, **btn_opts)
        self.clear_btn.pack(side="right", padx=3)

    def _handle_click_clear(self, event):
        if self.get_clear_setting and self.get_clear_setting():
            self.txt.delete("1.0", tk.END)
            self.update_count()

    def _on_key_release(self, event):
        self.update_count()
        if self.on_text_changed:
            self.on_text_changed(self.name)

    def update_count(self, hex_clean_len=None):
        raw_text = self.txt.get("1.0", tk.END)
        if raw_text.endswith("\n"):
            raw_text = raw_text[:-1]

        char_len = len(raw_text)
        byte_len = len(raw_text.encode("utf-8", errors="ignore"))

        if self.name == "Hexadecimal":
            self.count_lbl.configure(text=f"{char_len} chars ({byte_len} bytes)")
            if hex_clean_len is not None:
                if hex_clean_len % 2 != 0:
                    self.warning_badge.configure(text=f"⚠️ Odd hex digits ({hex_clean_len})")
                else:
                    self.warning_badge.configure(text="")
            else:
                clean = ''.join(c for c in raw_text if c.isalnum())
                if len(clean) % 2 != 0 and len(clean) > 0:
                    self.warning_badge.configure(text=f"⚠️ Odd hex digits ({len(clean)})")
                else:
                    self.warning_badge.configure(text="")
        else:
            self.count_lbl.configure(text=f"{char_len} chars ({byte_len} bytes)")
            self.warning_badge.configure(text="")

    def get_text(self):
        raw = self.txt.get("1.0", tk.END)
        return raw[:-1] if raw.endswith("\n") else raw

    def set_text(self, text):
        self.txt.delete("1.0", tk.END)
        self.txt.insert("1.0", text)
        self.update_count()
