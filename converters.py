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
import urllib.parse
from config import PYTHON_CODEC_MAP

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
            clean_bin = raw_data.replace("\n", " ").replace("\r", " ")
            chunks = clean_bin.split()
            byte_list = []
            for c in chunks:
                try:
                    byte_list.append(int(c, 2))
                except ValueError:
                    pass
            return bytes(byte_list)

        if fmt == "Hexadecimal":
            return cls.decode_hex_to_bytes(raw_data, options)

        if fmt == "BASE64":
            return base64.b64decode(raw_data.encode("utf-8"))

        if fmt == "Decimal":
            clean_dec = raw_data.replace("\n", " ").replace("\r", " ")
            chunks = clean_dec.split()
            byte_list = []
            for c in chunks:
                if c.isdigit():
                    val = int(c)
                    if 0 <= val <= 255:
                        byte_list.append(val)
            return bytes(byte_list)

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
            unquoted = urllib.parse.unquote_plus(raw_data)
            return unquoted.encode(codec, errors="replace")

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
            decoded_text = data_bytes.decode(codec, errors="replace")
            return urllib.parse.quote_plus(decoded_text)

        if target_fmt == "HTML Entities":
            decoded_text = data_bytes.decode(codec, errors="replace")
            return html.escape(decoded_text)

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
