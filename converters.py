"""
Conversion engines for ASCII to Hex offline tool.
Handles character encodings, line-by-line processing, strict/lenient validation,
and multi-format data transformations.
"""

import base64
import codecs
import html
import re
import string
from config import PYTHON_CODEC_MAP

# HTML 4.01 named entities (matching PHP htmlentities / asciitohex.com entities.js)
HTML4_ENTITIES = {
    34: "quot", 38: "amp", 60: "lt", 62: "gt", 160: "nbsp", 161: "iexcl",
    162: "cent", 163: "pound", 164: "curren", 165: "yen", 166: "brvbar", 167: "sect",
    168: "uml", 169: "copy", 170: "ordf", 171: "laquo", 172: "not", 173: "shy",
    174: "reg", 175: "macr", 176: "deg", 177: "plusmn", 178: "sup2", 179: "sup3",
    180: "acute", 181: "micro", 182: "para", 183: "middot", 184: "cedil", 185: "sup1",
    186: "ordm", 187: "raquo", 188: "frac14", 189: "frac12", 190: "frac34", 191: "iquest",
    192: "Agrave", 193: "Aacute", 194: "Acirc", 195: "Atilde", 196: "Auml", 197: "Aring",
    198: "AElig", 199: "Ccedil", 200: "Egrave", 201: "Eacute", 202: "Ecirc", 203: "Euml",
    204: "Igrave", 205: "Iacute", 206: "Icirc", 207: "Iuml", 208: "ETH", 209: "Ntilde",
    210: "Ograve", 211: "Oacute", 212: "Ocirc", 213: "Otilde", 214: "Ouml", 215: "times",
    216: "Oslash", 217: "Ugrave", 218: "Uacute", 219: "Ucirc", 220: "Uuml", 221: "Yacute",
    222: "THORN", 223: "szlig", 224: "agrave", 225: "aacute", 226: "acirc", 227: "atilde",
    228: "auml", 229: "aring", 230: "aelig", 231: "ccedil", 232: "egrave", 233: "eacute",
    234: "ecirc", 235: "euml", 236: "igrave", 237: "iacute", 238: "icirc", 239: "iuml",
    240: "eth", 241: "ntilde", 242: "ograve", 243: "oacute", 244: "ocirc", 245: "otilde",
    246: "ouml", 247: "divide", 248: "oslash", 249: "ugrave", 250: "uacute", 251: "ucirc",
    252: "uuml", 253: "yacute", 254: "thorn", 255: "yuml", 338: "OElig", 339: "oelig",
    352: "Scaron", 353: "scaron", 376: "Yuml", 402: "fnof", 710: "circ", 732: "tilde",
    913: "Alpha", 914: "Beta", 915: "Gamma", 916: "Delta", 917: "Epsilon", 918: "Zeta",
    919: "Eta", 920: "Theta", 921: "Iota", 922: "Kappa", 923: "Lambda", 924: "Mu",
    925: "Nu", 926: "Xi", 927: "Omicron", 928: "Pi", 929: "Rho", 931: "Sigma",
    932: "Tau", 933: "Upsilon", 934: "Phi", 935: "Chi", 936: "Psi", 937: "Omega",
    945: "alpha", 946: "beta", 947: "gamma", 948: "delta", 949: "epsilon", 950: "zeta",
    951: "eta", 952: "theta", 953: "iota", 954: "kappa", 955: "lambda", 956: "mu",
    957: "nu", 958: "xi", 959: "omicron", 960: "pi", 961: "rho", 962: "sigmaf",
    963: "sigma", 964: "tau", 965: "upsilon", 966: "phi", 967: "chi", 968: "psi",
    969: "omega", 977: "thetasym", 978: "upsih", 982: "piv", 8194: "ensp", 8195: "emsp",
    8201: "thinsp", 8204: "zwnj", 8205: "zwj", 8206: "lrm", 8207: "rlm", 8211: "ndash",
    8212: "mdash", 8216: "lsquo", 8217: "rsquo", 8218: "sbquo", 8220: "ldquo", 8221: "rdquo",
    8222: "bdquo", 8224: "dagger", 8225: "Dagger", 8226: "bull", 8230: "hellip", 8240: "permil",
    8242: "prime", 8243: "Prime", 8249: "lsaquo", 8250: "rsaquo", 8254: "oline", 8260: "frasl",
    8364: "euro", 8465: "image", 8472: "weierp", 8476: "real", 8482: "trade", 8501: "alefsym",
    8592: "larr", 8593: "uarr", 8594: "rarr", 8595: "darr", 8596: "harr", 8629: "crarr",
    8656: "lArr", 8657: "uArr", 8658: "rArr", 8659: "dArr", 8660: "hArr", 8704: "forall",
    8706: "part", 8707: "exist", 8709: "empty", 8711: "nabla", 8712: "isin", 8713: "notin",
    8715: "ni", 8719: "prod", 8721: "sum", 8722: "minus", 8727: "lowast", 8730: "radic",
    8733: "prop", 8734: "infin", 8736: "ang", 8743: "and", 8744: "or", 8745: "cap",
    8746: "cup", 8747: "int", 8756: "there4", 8764: "sim", 8773: "cong", 8776: "asymp",
    8800: "ne", 8801: "equiv", 8804: "le", 8805: "ge", 8834: "sub", 8835: "sup",
    8836: "nsub", 8838: "sube", 8839: "supe", 8853: "oplus", 8855: "otimes", 8869: "perp",
    8901: "sdot", 8968: "lceil", 8969: "rceil", 8970: "lfloor", 8971: "rfloor", 9001: "lang",
    9002: "rang", 9674: "loz", 9824: "spades", 9827: "clubs", 9829: "hearts", 9830: "diams",
}

class ConverterEngine:
    @staticmethod
    def get_codec(charset_name):
        """Map standard UI charset labels to Python codecs."""
        if not charset_name:
            return "utf-8"
        if charset_name in PYTHON_CODEC_MAP:
            return PYTHON_CODEC_MAP[charset_name]
        
        # Clean fallback
        clean_name = charset_name.lower().replace("-", "_").replace(" ", "_")
        try:
            codecs.lookup(clean_name)
            return clean_name
        except LookupError:
            return "utf-8"

    @staticmethod
    def clean_hex_input(
        raw_hex,
        accept_0x_prefix=True,
        accept_x_escape=True,
        accept_percent_escape=True,
        allow_separators=True,
        strict_validation=False,
        ignore_non_hex=False,
        odd_hex_action="Error"
    ):
        """
        Clean and validate raw hex text into pure hex pairs.
        Returns clean hex string or raises ValueError if invalid.
        """
        text = raw_hex.strip()
        if not text:
            return ""

        # Remove C-escapes \xHH if allowed
        if accept_x_escape:
            text = re.sub(r'\\x([0-9a-fA-F]{2})', r'\1', text)
            text = text.replace(r'\x', '')

        # Remove URL percent encodings %HH if allowed
        if accept_percent_escape:
            text = re.sub(r'%([0-9a-fA-F]{2})', r'\1', text)
            text = text.replace('%', '')

        # Remove 0x or 0X prefixes if allowed
        if accept_0x_prefix:
            text = re.sub(r'0[xX]', '', text)

        # Remove common separators / whitespace
        if allow_separators:
            for sep in [' ', '\t', '\n', '\r', '-', '_', ':', ',', ';']:
                text = text.replace(sep, '')

        # Strict validation check
        if strict_validation:
            if not all(c in string.hexdigits for c in text):
                raise ValueError("Strict validation error: contains non-hex characters.")

        # Ignore non-hex if lenient mode
        if ignore_non_hex and not strict_validation:
            text = ''.join(c for c in text if c in string.hexdigits)

        # Check odd hex length
        if len(text) % 2 != 0:
            if odd_hex_action == "Pad left with zeros" or odd_hex_action == "Pad left with 0":
                text = "0" + text
            else:
                raise ValueError(f"Odd hex length ({len(text)} digits).")

        return text

    @classmethod
    def decode_hex_to_bytes(cls, raw_hex, options):
        """Clean hex input according to options and return bytes."""
        clean_hex = cls.clean_hex_input(
            raw_hex,
            accept_0x_prefix=options.get("accept_0x_prefix", True),
            accept_x_escape=options.get("accept_x_escape", True),
            accept_percent_escape=options.get("accept_percent_escape", True),
            allow_separators=options.get("allow_separators", True),
            strict_validation=options.get("strict_validation", False),
            ignore_non_hex=options.get("ignore_non_hex", False),
            odd_hex_action=options.get("odd_hex_action", "Error")
        )
        if not clean_hex:
            return b""
        return bytes.fromhex(clean_hex)

    @classmethod
    def format_bytes_to_hex(cls, data_bytes, options):
        """Format raw bytes into hex string based on options."""
        if not data_bytes:
            return ""

        hex_format = options.get("hex_format", "plain")
        hex_case = options.get("hex_case", "uppercase")
        byte_sep_key = options.get("byte_separator", "space")
        bytes_per_line = int(options.get("bytes_per_line", 0) or 0)
        line_sep_choice = options.get("line_separator", r"LF (\n)")
        insert_final_newline = options.get("insert_final_newline", False)

        line_sep = "\r\n" if "CRLF" in line_sep_choice else "\n"
        sep_map = {
            "none": "",
            "space": " ",
            "colon": ":",
            "dash": "-",
            "underscore": "_",
            "comma": ",",
            "semi-colon": ";"
        }
        sep = sep_map.get(byte_sep_key, " ")

        fmt_spec = "02X" if hex_case == "uppercase" else "02x"

        # Format individual byte tokens
        tokens = []
        for b in data_bytes:
            hh = f"{b:{fmt_spec}}"
            if hex_format == "0x":
                tokens.append(f"0x{hh}")
            elif hex_format == "c_escape":
                tokens.append(f"\\x{hh}")
            elif hex_format == "percent":
                tokens.append(f"%{hh}")
            else:
                tokens.append(hh)

        # Format lines and wrapping
        if bytes_per_line > 0:
            lines = []
            for i in range(0, len(tokens), bytes_per_line):
                chunk = tokens[i:i + bytes_per_line]
                lines.append(sep.join(chunk))
            result = line_sep.join(lines)
        else:
            result = sep.join(tokens)

        if insert_final_newline and result:
            result += line_sep

        return result

    @classmethod
    def decode_to_bytes(cls, raw_data, fmt, options):
        """Convert input data string of given format into raw bytes."""
        charset = options.get("charset", "UTF-8")
        codec = cls.get_codec(charset)

        if fmt == "Text (ASCII / ANSI)":
            return raw_data.encode(codec, errors="replace")

        if fmt == "Binary":
            bits = re.sub(r'[^01]', '', raw_data)
            return bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))

        if fmt == "Hexadecimal":
            return cls.decode_hex_to_bytes(raw_data, options)

        if fmt == "BASE64":
            b64 = raw_data.replace("-", "+").replace("_", "/")
            b64 = re.sub(r'[^A-Za-z0-9+/]', '', b64)
            rest = len(b64) % 4
            if rest == 1:
                b64 = b64[:-1]
            elif rest:
                b64 += "=" * (4 - rest)
            return base64.b64decode(b64)

        if fmt == "Decimal":
            numbers = re.findall(r'\d+', raw_data)
            return bytes(int(n[-8:]) % 256 for n in numbers)

        if fmt == "ROT13":
            alphabet_l = string.ascii_lowercase
            alphabet_u = string.ascii_uppercase
            rot13_map = str.maketrans(
                alphabet_l + alphabet_u,
                alphabet_l[13:] + alphabet_l[:13] + alphabet_u[13:] + alphabet_u[:13]
            )
            rotated = raw_data.translate(rot13_map)
            return rotated.encode(codec, errors="replace")

        if fmt == "URL Encoded":
            raw_bytes = raw_data.encode(codec, errors="replace")
            out = bytearray()
            i = 0
            n = len(raw_bytes)
            hex_bytes = set(b"0123456789ABCDEFabcdef")
            while i < n:
                b = raw_bytes[i]
                if b == 43:  # '+' -> space
                    out.append(32)
                    i += 1
                elif b == 37 and i + 2 < n and raw_bytes[i + 1] in hex_bytes and raw_bytes[i + 2] in hex_bytes:
                    out.append(int(raw_bytes[i + 1:i + 3].decode("ascii"), 16))
                    i += 3
                else:
                    out.append(b)
                    i += 1
            return bytes(out)

        if fmt == "HTML Entities":
            unescaped = html.unescape(raw_data)
            return unescaped.encode(codec, errors="replace")

        return b""

    @classmethod
    def encode_from_bytes(cls, data_bytes, target_fmt, options):
        """Convert raw bytes into target format string."""
        charset = options.get("charset", "UTF-8")
        codec = cls.get_codec(charset)

        if target_fmt == "Text (ASCII / ANSI)":
            return data_bytes.decode(codec, errors="replace")

        if target_fmt == "Binary":
            return " ".join(f"{b:08b}" for b in data_bytes)

        if target_fmt == "Hexadecimal":
            return cls.format_bytes_to_hex(data_bytes, options)

        if target_fmt == "BASE64":
            return base64.b64encode(data_bytes).decode("utf-8")

        if target_fmt == "Decimal":
            return " ".join(str(b) for b in data_bytes)

        if target_fmt == "ROT13":
            decoded_text = data_bytes.decode(codec, errors="replace")
            alphabet_l = string.ascii_lowercase
            alphabet_u = string.ascii_uppercase
            rot13_map = str.maketrans(
                alphabet_l + alphabet_u,
                alphabet_l[13:] + alphabet_l[:13] + alphabet_u[13:] + alphabet_u[:13]
            )
            return decoded_text.translate(rot13_map)

        if target_fmt == "URL Encoded":
            out = []
            for b in data_bytes:
                if (48 <= b <= 57) or (65 <= b <= 90) or (97 <= b <= 122) or b in (45, 95, 46):
                    out.append(chr(b))
                elif b == 32:
                    out.append("+")
                else:
                    out.append(f"%{b:02X}")
            return "".join(out)

        if target_fmt == "HTML Entities":
            decoded_text = data_bytes.decode(codec, errors="replace")
            out = []
            for ch in decoded_text:
                cp = ord(ch)
                if cp == 39:
                    out.append("&#039;")
                elif cp in HTML4_ENTITIES:
                    out.append(f"&{HTML4_ENTITIES[cp]};")
                else:
                    out.append(ch)
            return "".join(out)

        return ""

    @classmethod
    def convert_data(cls, raw_data, source_fmt, options):
        """
        Main conversion dispatcher supporting optional line-by-line processing.
        Returns a dict mapping field names to converted text output.
        """
        process_lbl = options.get("process_line_by_line", False)
        line_sep_choice = options.get("line_separator", r"LF (\n)")
        line_sep = "\r\n" if "CRLF" in line_sep_choice else "\n"

        if process_lbl:
            lines = raw_data.splitlines()
            if not lines:
                lines = [""]

            # Convert each line
            line_results = {field: [] for field in [
                "Text (ASCII / ANSI)", "Binary", "Hexadecimal", "BASE64",
                "Decimal", "ROT13", "URL Encoded", "HTML Entities"
            ]}

            for line in lines:
                if not line and source_fmt != "Text (ASCII / ANSI)":
                    b_data = b""
                else:
                    b_data = cls.decode_to_bytes(line, source_fmt, options)

                for field in line_results.keys():
                    res = cls.encode_from_bytes(b_data, field, options)
                    line_results[field].append(res)

            output = {}
            for field, res_list in line_results.items():
                output[field] = line_sep.join(res_list)
            return output

        else:
            b_data = cls.decode_to_bytes(raw_data, source_fmt, options)
            output = {}
            for field in [
                "Text (ASCII / ANSI)", "Binary", "Hexadecimal", "BASE64",
                "Decimal", "ROT13", "URL Encoded", "HTML Entities"
            ]:
                output[field] = cls.encode_from_bytes(b_data, field, options)
            return output
