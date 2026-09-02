"""
ASCII to Hex ...and other free text conversion tools
Main application entry point with combined ultra-compact header and
responsive scrollable settings drawer.
"""

import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox
import string

from config import ALL_CHARSETS, FIELDS_DATA, HEX_FORMAT_OPTIONS, BYTE_SEPARATOR_OPTIONS
from converters import ConverterEngine
from ui_components import SettingsPanel, CardFrame

def get_asset_path(filename):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, filename)
    return os.path.join(os.path.abspath("."), filename)

class AsciiToHexOfflineTool(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ASCII to Hex ...and other free text conversion tools")

        icon_path = get_asset_path("ASCII_to_HEX.ico")
        if os.path.exists(icon_path):
            try:
                self.iconbitmap(icon_path)
            except Exception:
                pass

        # Screen resolution detection (90% window size)
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        width = int(screen_width * 0.9)
        height = int(screen_height * 0.9)
        x_offset = int(screen_width * 0.05)
        y_offset = int(screen_height * 0.05)

        self.geometry(f"{width}x{height}+{x_offset}+{y_offset}")
        self.minsize(750, 550)

        # State Management
        self.dark_mode = False
        self.click_to_clear_enabled = tk.BooleanVar(value=False)
        self.settings_visible = False

        # Option Variables for Converter Engine & UI Settings
        self.state_vars = {
            "charset": tk.StringVar(value="UTF-8"),
            "hex_format": tk.StringVar(value="plain"),
            "hex_case": tk.StringVar(value="uppercase"),
            "byte_separator": tk.StringVar(value="space"),
            "live_preview": tk.BooleanVar(value=False),
            "process_line_by_line": tk.BooleanVar(value=False),
            "strict_validation": tk.BooleanVar(value=False),
            "accept_0x_prefix": tk.BooleanVar(value=True),
            "accept_x_escape": tk.BooleanVar(value=True),
            "accept_percent_escape": tk.BooleanVar(value=True),
            "allow_separators": tk.BooleanVar(value=True),
            "ignore_non_hex": tk.BooleanVar(value=False),
            "odd_hex_action": tk.StringVar(value="Error"),
            "bytes_per_line": tk.IntVar(value=0),
            "line_separator": tk.StringVar(value=r"LF (\n)"),
            "insert_final_newline": tk.BooleanVar(value=False)
        }

        self.cards = {}
        self.active_source_field = None
        self.setup_ui()
        self.apply_theme()

    def setup_ui(self):
        # Ultra-Compact Top Header Frame
        self.header = tk.Frame(self, padx=18, pady=5)
        self.header.pack(fill="x", pady=(0, 2))

        self.title_frame = tk.Frame(self.header)
        self.title_frame.pack(side="left")

        self.title_lbl = tk.Label(self.title_frame, text="ASCII to Hex", font=("Days One", 22, "bold"))
        self.title_lbl.pack(anchor="w")
        self.subtitle_lbl = tk.Label(self.title_frame, text="...and other free text conversion tools", font=("Droid Sans", 12))
        self.subtitle_lbl.pack(anchor="w")

        # Quick Control Toolbar in Header
        self.toggles_frame = tk.Frame(self.header)
        self.toggles_frame.pack(side="right")

        self.tf_left = tk.Frame(self.toggles_frame)
        self.tf_left.pack(side="left")

        self.tf_right = tk.Frame(self.toggles_frame)
        self.tf_right.pack(side="left", padx=(10, 0))

        # Quick Charset
        tk.Label(self.tf_left, text="Charset:", font=("Segoe UI", 9, "bold")).pack(side="left", padx=(2, 2))
        self.quick_cs_combo = ttk.Combobox(self.tf_left, textvariable=self.state_vars["charset"], values=ALL_CHARSETS, width=18, state="readonly")
        self.quick_cs_combo.pack(side="left", padx=(0, 8))
        self.quick_cs_combo.bind("<<ComboboxSelected>>", lambda e: self._on_settings_changed())

        # Quick Hex Format
        tk.Label(self.tf_left, text="Hex:", font=("Segoe UI", 9, "bold")).pack(side="left", padx=(4, 2))
        self.quick_fmt_combo = ttk.Combobox(self.tf_left, textvariable=self.state_vars["hex_format"], values=[val for val, label in HEX_FORMAT_OPTIONS], width=10, state="readonly")
        self.quick_fmt_combo.pack(side="left", padx=(0, 8))
        self.quick_fmt_combo.bind("<<ComboboxSelected>>", lambda e: self._on_settings_changed())

        # Quick Live Preview Checkbox
        self.live_cb = tk.Checkbutton(self.tf_left, text="Live Preview", variable=self.state_vars["live_preview"], command=self._on_settings_changed, font=("Segoe UI", 9))
        self.live_cb.pack(side="left", padx=4)

        # Auto-Clear Checkbox
        self.clear_toggle = tk.Checkbutton(self.tf_right, text="Auto-Clear", variable=self.click_to_clear_enabled, font=("Segoe UI", 9))
        self.clear_toggle.pack(side="left", padx=4)

        # All Settings Accordion Toggle Button
        self.settings_toggle_btn = tk.Button(
            self.tf_right, text="⚙ All Settings ▼",
            command=self.toggle_settings_panel, relief="flat",
            bg="#00838F", fg="white", font=("Segoe UI", 9, "bold"),
            padx=10, pady=4, cursor="hand2"
        )
        self.settings_toggle_btn.pack(side="left", padx=6)

        # Encoding Table Viewer Button
        self.viewer_btn = tk.Button(
            self.tf_right, text="📖 ASCII Table",
            command=self.open_encoding_viewer, relief="flat",
            bg="#2E7D32", fg="white", font=("Segoe UI", 9, "bold"),
            padx=10, pady=4, cursor="hand2"
        )
        self.viewer_btn.pack(side="left", padx=4)

        # Dark Mode Toggle Button
        self.mode_btn = tk.Button(
            self.tf_right, text="🌙 Dark Mode",
            command=self.toggle_dark_mode, relief="flat",
            padx=12, pady=4, font=("Segoe UI", 9, "bold"), cursor="hand2"
        )
        self.mode_btn.pack(side="left", padx=4)

        # Main Scrollable Canvas Area
        self.canvas = tk.Canvas(self, highlightthickness=0, bd=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scroll_content = tk.Frame(self.canvas, bd=0, highlightthickness=0)

        self.canvas_window = self.canvas.create_window((0, 0), window=self.scroll_content, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.scroll_content.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.bind("<Configure>", self._on_configure)

        # MouseWheel scroll bindings
        self.bind_all("<MouseWheel>", self._on_mousewheel)
        self.bind_all("<Button-4>", self._on_mousewheel)
        self.bind_all("<Button-5>", self._on_mousewheel)

        # Responsive SettingsPanel Drawer (placed inside scroll_content)
        self.settings_panel = SettingsPanel(
            self.scroll_content,
            state_vars=self.state_vars,
            on_option_changed_callback=self._on_settings_changed,
            padx=10, pady=5
        )

        # Create Cards
        for data in FIELDS_DATA:
            card = CardFrame(
                self.scroll_content,
                data=data,
                on_convert=self.convert,
                on_copy=self.copy_to_clipboard,
                on_clear_all=self.clear_all,
                on_text_changed=self._on_card_text_changed,
                get_clear_setting=lambda: self.click_to_clear_enabled.get()
            )
            self.cards[data["label"]] = card

    def toggle_settings_panel(self):
        self.settings_visible = not self.settings_visible
        if self.settings_visible:
            self.settings_toggle_btn.configure(text="⚙ All Settings ▲", bg="#00695C")
        else:
            self.settings_toggle_btn.configure(text="⚙ All Settings ▼", bg="#00838F")
        self.realign_grid()

    def _on_canvas_configure(self, event):
        if hasattr(self, 'canvas_window') and self.canvas_window:
            self.canvas.itemconfig(self.canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        # Prevent mouse wheel scrolling main canvas when scrolling inside modal/toplevel windows
        if event.widget and hasattr(event.widget, "winfo_toplevel"):
            try:
                if event.widget.winfo_toplevel() != self:
                    return
            except Exception:
                pass
        if event.num == 4:
            self.canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            self.canvas.yview_scroll(1, "units")
        else:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _on_configure(self, event):
        if event.widget == self:
            # Constrain window dimensions if moved to a smaller monitor while unmaximized
            try:
                if self.wm_state() != 'zoomed':
                    scr_w = self.winfo_screenwidth()
                    scr_h = self.winfo_screenheight()
                    cur_w = self.winfo_width()
                    cur_h = self.winfo_height()
                    if cur_w > scr_w or cur_h > scr_h:
                        new_w = min(cur_w, int(scr_w * 0.9))
                        new_h = min(cur_h, int(scr_h * 0.9))
                        self.geometry(f"{new_w}x{new_h}")
            except Exception:
                pass
            self.realign_grid()

    def _reflow_header(self, width):
        if not hasattr(self, 'title_frame') or not hasattr(self, 'toggles_frame'):
            return

        if width >= 1150:
            self.title_frame.pack(side="left", anchor="w")
            self.toggles_frame.pack(side="right", anchor="e")
            self.tf_left.pack(side="left", anchor="w")
            self.tf_right.pack(side="left", anchor="w", padx=(10, 0))
        elif width >= 780:
            self.title_frame.pack(side="top", anchor="w")
            self.toggles_frame.pack(side="top", anchor="w", pady=(4, 0))
            self.tf_left.pack(side="left", anchor="w")
            self.tf_right.pack(side="left", anchor="w", padx=(10, 0))
        else:
            self.title_frame.pack(side="top", anchor="w")
            self.toggles_frame.pack(side="top", anchor="w", pady=(4, 0))
            self.tf_left.pack(side="top", anchor="w", pady=(2, 0))
            self.tf_right.pack(side="top", anchor="w", pady=(4, 0), padx=0)

    def realign_grid(self, event=None):
        width = self.winfo_width()
        self._reflow_header(width)

        # Update settings panel responsive multi-column layout
        if hasattr(self, 'settings_panel') and self.settings_panel:
            self.settings_panel.update_responsive_layout(width)

        # Compute column count based on window width:
        # >= 1500px (e.g. 1080p maximized): 4 columns (8 cards = 2 equal rows of 4!)
        # >= 1050px (e.g. 1600x900 maximized): 3 columns
        # >= 700px: 2 columns
        # < 700px: 1 column
        cols = 4 if width >= 1500 else 3 if width >= 1050 else 2 if width >= 700 else 1

        # Position or hide Settings Panel inside scrollable area
        if hasattr(self, 'settings_panel') and self.settings_panel:
            if self.settings_visible:
                self.settings_panel.grid(row=0, column=0, columnspan=cols, sticky="ew", padx=8, pady=(5, 10))
                start_row = 1
            else:
                self.settings_panel.grid_forget()
                start_row = 0
        else:
            start_row = 0

        # Position Conversion Cards
        num_cards = len(self.cards)
        total_rows = start_row + ((num_cards + cols - 1) // cols)

        for i, (name, card) in enumerate(self.cards.items()):
            r = start_row + (i // cols)
            c = i % cols
            card.grid(row=r, column=c, sticky="nsew", padx=8, pady=8)

        for r in range(total_rows):
            self.scroll_content.grid_rowconfigure(r, weight=1)

        for c in range(cols):
            self.scroll_content.grid_columnconfigure(c, weight=1)

    def get_options_dict(self):
        return {key: var.get() for key, var in self.state_vars.items()}

    def convert(self, source_format):
        raw_text = self.cards[source_format].get_text()
        if not raw_text and source_format != "Text (ASCII / ANSI)":
            return

        self.active_source_field = source_format
        options = self.get_options_dict()

        try:
            results = ConverterEngine.convert_data(raw_text, source_format, options)
            for field_name, card in self.cards.items():
                if field_name == source_format:
                    card.update_count()
                    continue
                val = results.get(field_name, "")
                card.set_text(val)
        except ValueError as err:
            messagebox.showerror("Conversion Error", str(err))
        except Exception as err:
            messagebox.showerror("Conversion Error", f"An unexpected error occurred: {err}")

    def _on_card_text_changed(self, source_format):
        if self.state_vars["live_preview"].get():
            self.convert(source_format)

    def _on_settings_changed(self):
        if self.active_source_field and self.cards[self.active_source_field].get_text():
            self.convert(self.active_source_field)

    def clear_all(self):
        for card in self.cards.values():
            card.set_text("")
        self.active_source_field = None

    def copy_to_clipboard(self, text_widget):
        raw = text_widget.get("1.0", tk.END).strip()
        self.clipboard_clear()
        self.clipboard_append(raw)
        messagebox.showinfo("Copied", "Text copied to clipboard!")

    def open_encoding_viewer(self):
        from encoding_viewer import EncodingTableViewerWindow
        win = EncodingTableViewerWindow(self, dark_mode=self.dark_mode)
        win.grab_set()

    def toggle_dark_mode(self):
        self.dark_mode = not self.dark_mode
        self.apply_theme()

    def apply_theme(self):
        main_bg = "#121212" if self.dark_mode else "#F5F5F5"
        header_bg = "#1E1E1E" if self.dark_mode else "#FFFFFF"
        card_border = "#333333" if self.dark_mode else "#E0E0E0"
        text_fg = "#FFFFFF" if self.dark_mode else "#222222"
        secondary_fg = "#B0BEC5" if self.dark_mode else "#222222"

        if self.dark_mode:
            btn_text = "☀ Light Mode"
            btn_bg = "#EEEEEE"
            btn_fg = "#212121"
        else:
            btn_text = "🌙 Dark Mode"
            btn_bg = "#333333"
            btn_fg = "#FFFFFF"

        self.configure(bg=main_bg)
        self.header.configure(bg=header_bg)
        self.title_frame.configure(bg=header_bg)
        self.title_lbl.configure(bg=header_bg, fg=text_fg)
        self.subtitle_lbl.configure(bg=header_bg, fg=secondary_fg)
        self.toggles_frame.configure(bg=header_bg)

        self.mode_btn.configure(
            text=btn_text, bg=btn_bg, fg=btn_fg,
            activebackground=btn_fg, activeforeground=btn_bg
        )

        self.clear_toggle.configure(
            bg=header_bg, fg=text_fg,
            selectcolor="#424242" if self.dark_mode else "white",
            activebackground=header_bg, activeforeground=text_fg
        )

        self.live_cb.configure(
            bg=header_bg, fg=text_fg,
            selectcolor="#424242" if self.dark_mode else "white",
            activebackground=header_bg, activeforeground=text_fg
        )

        self.settings_panel.configure(
            bg=header_bg, fg=text_fg,
            highlightbackground=card_border
        )
        self._update_child_colors(self.settings_panel, header_bg, text_fg)

        self.canvas.configure(bg=main_bg)
        self.scroll_content.configure(bg=main_bg)

        for card in self.cards.values():
            bg_color = card.data["bg_dark"] if self.dark_mode else card.data["bg_light"]
            card.configure(bg=bg_color, highlightbackground=card_border)
            card.header_row.configure(bg=bg_color)
            card.lbl.configure(bg=bg_color, fg=text_fg)
            card.warning_badge.configure(bg=bg_color)
            card.count_lbl.configure(bg=bg_color, fg=secondary_fg)
            card.txt.configure(
                bg="#1E1E1E" if self.dark_mode else "#FFFFFF",
                fg=text_fg, insertbackground=text_fg
            )
            card.btn_row.configure(bg=bg_color)
            self._update_child_colors(card.header_row, bg_color, text_fg)

    def _update_child_colors(self, parent, bg, fg):
        for child in parent.winfo_children():
            classname = child.winfo_class()
            if classname not in ("TCombobox", "TScrollbar", "Combobox", "Spinbox"):
                try:
                    if isinstance(child, (tk.Label, tk.Checkbutton, tk.Button, tk.LabelFrame)):
                        child.configure(bg=bg, fg=fg)
                        if isinstance(child, tk.Checkbutton):
                            child.configure(selectcolor="#424242" if self.dark_mode else "white")
                    elif isinstance(child, tk.Frame):
                        child.configure(bg=bg)
                        self._update_child_colors(child, bg, fg)
                except tk.TclError:
                    pass

if __name__ == "__main__":
    app = AsciiToHexOfflineTool()
    app.mainloop()