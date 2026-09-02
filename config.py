"""
Configuration and constants for ASCII to Hex converter tool.
"""

FIELDS_DATA = [
    {"label": "Text (ASCII / ANSI)", "accent": "#3B82F6", "bg_light": "#FFF9C4", "bg_dark": "#B8621B"},
    {"label": "Binary", "accent": "#10B981", "bg_light": "#C3FDB8", "bg_dark": "#053220"},
    {"label": "Hexadecimal", "accent": "#A855F7", "bg_light": "#B2EBF2", "bg_dark": "#166678"},
    {"label": "BASE64", "accent": "#EF4444", "bg_light": "#EBDDE2", "bg_dark": "#670D2F"},
    {"label": "Decimal", "accent": "#F59E0B", "bg_light": "#CFECEC", "bg_dark": "#046582"},
    {"label": "ROT13", "accent": "#F43F5E", "bg_light": "#FDD7FD", "bg_dark": "#C060A1"},
    {"label": "URL Encoded", "accent": "#06B6D4", "bg_light": "#E1F5FE", "bg_dark": "#19386D"},
    {"label": "HTML Entities", "accent": "#65A30D", "bg_light": "#B9F6CA", "bg_dark": "#2E4F4F"}
]

CHARSET_GROUPS = {
    "Popular": ["UTF-8", "ASCII", "ISO-8859-1", "Windows-1252"],
    "ISO-8859 Series": [
        "ISO-8859-1", "ISO-8859-2", "ISO-8859-3", "ISO-8859-4", "ISO-8859-5",
        "ISO-8859-6", "ISO-8859-7", "ISO-8859-8", "ISO-8859-9", "ISO-8859-10",
        "ISO-8859-13", "ISO-8859-14", "ISO-8859-15", "ISO-8859-16"
    ],
    "Windows Code Pages": [
        "Windows-1250", "Windows-1251", "Windows-1252", "Windows-1253",
        "Windows-1254", "Windows-1255", "Windows-1256", "Windows-1257", "Windows-1258"
    ],
    "Chinese & Japanese": [
        "BIG-5", "GB18030", "EUC-CN", "EUC-JP", "EUC-KR", "EUC-TW",
        "CP932", "CP936", "CP950", "ISO-2022-JP", "ISO-2022-KR", "SJIS"
    ],
    "Cyrillic": ["KOI8-R", "KOI8-U", "CP850", "CP866"],
    "Unicode": [
        "UTF-8", "UTF-16", "UTF-16LE", "UTF-16BE", "UTF-32", "UTF-32LE", "UTF-32BE",
        "UCS-2", "UCS-4", "UTF-7"
    ],
    "Other": ["CP50220", "CP50221", "CP50222", "CP51932", "UHC", "ArmSCII-8"]
}

ALL_CHARSETS = []
for group_list in CHARSET_GROUPS.values():
    for cs in group_list:
        if cs not in ALL_CHARSETS:
            ALL_CHARSETS.append(cs)

# Standard Python Codec Lookup Aliases
PYTHON_CODEC_MAP = {
    "UTF-8": "utf-8",
    "ASCII": "ascii",
    "ISO-8859-1": "iso-8859-1",
    "ISO-8859-2": "iso-8859-2",
    "ISO-8859-3": "iso-8859-3",
    "ISO-8859-4": "iso-8859-4",
    "ISO-8859-5": "iso-8859-5",
    "ISO-8859-6": "iso-8859-6",
    "ISO-8859-7": "iso-8859-7",
    "ISO-8859-8": "iso-8859-8",
    "ISO-8859-9": "iso-8859-9",
    "ISO-8859-10": "iso-8859-10",
    "ISO-8859-13": "iso-8859-13",
    "ISO-8859-14": "iso-8859-14",
    "ISO-8859-15": "iso-8859-15",
    "ISO-8859-16": "iso-8859-16",
    "Windows-1250": "cp1250",
    "Windows-1251": "cp1251",
    "Windows-1252": "cp1252",
    "Windows-1253": "cp1253",
    "Windows-1254": "cp1254",
    "Windows-1255": "cp1255",
    "Windows-1256": "cp1256",
    "Windows-1257": "cp1257",
    "Windows-1258": "cp1258",
    "BIG-5": "big5",
    "GB18030": "gb18030",
    "EUC-CN": "gb2312",
    "EUC-JP": "euc_jp",
    "EUC-KR": "euc_kr",
    "EUC-TW": "euc_tw",
    "CP932": "cp932",
    "CP936": "cp936",
    "CP950": "cp950",
    "ISO-2022-JP": "iso2022_jp",
    "ISO-2022-KR": "iso2022_kr",
    "SJIS": "shift_jis",
    "KOI8-R": "koi8_r",
    "KOI8-U": "koi8_u",
    "CP850": "cp850",
    "CP866": "cp866",
    "UTF-16": "utf-16",
    "UTF-16LE": "utf-16-le",
    "UTF-16BE": "utf-16-be",
    "UTF-32": "utf-32",
    "UTF-32LE": "utf-32-le",
    "UTF-32BE": "utf-32-be",
    "UCS-2": "utf-16",
    "UCS-4": "utf-32",
    "UTF-7": "utf-7",
}

HEX_FORMAT_OPTIONS = [
    ("plain", "Plain (deadbeef)"),
    ("0x", "0x… prefix"),
    ("c_escape", r"C escape (\xHH)"),
    ("percent", "Percent (%HH)")
]

BYTE_SEPARATOR_OPTIONS = [
    ("none", "None"),
    ("space", "Spaces"),
    ("colon", "Colon (:)"),
    ("dash", "Dash (-)"),
    ("underscore", "Underscore (_)"),
    ("comma", "Comma (,)"),
    ("semi-colon", "Semi-colon (;)")
]

ODD_HEX_OPTIONS = ["Error", "Pad left with zeros"]
LINE_SEPARATOR_OPTIONS = [r"LF (\n)", r"CRLF (\r\n)"]
