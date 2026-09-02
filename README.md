# ASCII to Hex Converter & Offline Text Utilities

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-blue.svg)](https://github.com/vadaliya/ascii-to-hex-offline-tool/releases)
[![Latest Release](https://img.shields.io/github/v/release/vadaliya/ascii-to-hex-offline-tool?color=orange)](https://github.com/vadaliya/ascii-to-hex-offline-tool/releases)

A powerful, privacy-first offline desktop application for real-time text and byte conversions. Convert **ASCII / ANSI Text**, **Hexadecimal**, **Binary**, **BASE64**, **Decimal**, **ROT13**, **URL Encoded**, and **HTML Entities** instantly with support for over 50 text character sets and advanced encoding parameters.

---

## ✨ Features

- **Multi-Format Real-Time Conversion**: Converts between Text, Binary, Hex, Base64, Decimal, ROT13, URL Encoded, and HTML Entities.
- **50+ Text Encodings**: Full support for UTF-8, UTF-16, ISO-8859 series, Windows Code Pages (1250-1258), Asian encodings (Shift-JIS, GB18030, BIG5), Cyrillic (KOI8-R), and Unicode encodings.
- **Advanced Hex Formatting**:
  - Formats output as Plain (`4865`), `0x` prefix (`0x48 0x65`), C escape (`\x48\x65`), or Percent (`%48%65`).
  - Customizable byte separators (Spaces, Colons, Dashes, Underscores, Commas, Semi-colons).
  - Uppercase vs Lowercase hex letter output.
  - Byte wrapping per line and custom line separators (`LF \n` vs `CRLF \r\n`).
- **Flexible Hex Decoding**:
  - Parses `0x` prefixes, `\xHH` C-escapes, and `%HH` percent encodings automatically.
  - Strict validation mode vs Lenient mode (ignoring non-hex characters).
  - Odd hex length handling: Throw error vs Auto-pad left with `0`.
- **Responsive & Adaptable UI**:
  - Ultra-compact top toolbar with collapsible settings drawer.
  - Responsive multi-column layout (4 columns on 1080p, 3 on 900p, 2 on 768p, 1 on small screens).
  - Cross-monitor bounds auto-scaling for multi-display setups.
- **Character & Byte Counters**: Dynamic status counters and odd-hex pair warning indicators (`⚠️ Odd hex digits`).
- **Dark Mode Support**: Seamless toggle between Light Mode and Dark Mode.
- **100% Offline & Private**: Runs completely locally on your system with zero network requests.

---

## 🚀 Quick Start

### Running from Python Source

1. Clone this repository:
   ```bash
   git clone https://github.com/vadaliya/ascii-to-hex-offline-tool.git
   cd ascii-to-hex-offline-tool
   ```

2. Run the application:
   ```bash
   python "ASCII to Hex.py"
   ```

---

## 📦 Building Standalone Executable (`.exe`)

You can compile the app into a single standalone `.exe` file using PyInstaller:

```bash
pip install pyinstaller
pyinstaller "ASCII to Hex.spec" --noconfirm
```

The compiled binary will be generated in the `dist/` directory:
```
dist/ASCII to Hex.exe
```

---

## 📁 Repository Architecture

```
ascii-to-hex-offline-tool/
├── ASCII to Hex.py           # Main application entry point & responsive window management (PySide6)
├── config.py                 # Encodings, themes, neon color palettes, and default configurations
├── converters.py             # Core transformation engines, Python codecs, and validation rules
├── pyside_components.py      # Custom PySide6 PanelWidget, SettingsDrawer, and QSS style sheets
├── pyside_encoding_viewer.py # Interactive ASCII & extended encoding table viewer dialog
├── ASCII to Hex.spec        # PyInstaller build specification file
└── ASCII_to_HEX.ico          # Application icon asset
```

---

## 🙏 Inspiration & Credits

This tool was inspired by the popular web utility [asciitohex.com](https://www.asciitohex.com/) — reimagined as a modern, privacy-first, 100% offline desktop application with dark obsidian aesthetics, multi-encoding support, and real-time omni-directional conversion.

---

## 📜 License

This project is licensed under the [MIT License](LICENSE).
