"""Check explicit translation lookups and keyboard map/control compatibility."""
import ast
import json
import re
from pathlib import Path
from gen_translations import ROOT, STRING, TOKEN, render


def check_catalog_coverage():
    catalog, _ = render()
    entries = {}
    for line in catalog.splitlines():
        match = re.fullmatch(r"\s*\{(" + STRING + r"), (" + STRING + r")\},", line)
        if match:
            entries[json.loads(match[1])] = json.loads(match[2])
    macros = {"IPSTR": "%d.%d.%d.%d"}
    icons = (ROOT / "main/ui/icons.h").read_text(encoding="utf-8")
    for name, value in re.findall(r'#define\s+(ICON_\w+)\s+"([^"\n]+)"', icons):
        macros[name] = bytes.fromhex(value.replace("\\x", "")).decode("utf-8")
    missing = set()
    pattern = r"ui_tr\(\s*(" + TOKEN + r"(?:\s*" + TOKEN + r")*)\s*\)"
    for path in (ROOT / "main/ui").glob("*.c"):
        for match in re.finditer(pattern, path.read_text(encoding="utf-8")):
            value = "".join(macros[token] if token in macros else ast.literal_eval(token)
                            for token in re.findall(TOKEN, match[1]))
            if value not in entries:
                missing.add(value)
    if missing:
        raise ValueError(f"Missing explicit UI translations: {sorted(missing)!r}")


def check_keyboard():
    source = (ROOT / "main/ui/ui_keyboard.c").read_text(encoding="utf-8")

    def keys(name):
        body = re.search(r"static const char \*const " + name + r"\[\] = \{(.*?)\};", source, re.S)[1]
        return [ast.literal_eval(token) if token.startswith(chr(34)) else token
                for token in re.findall(STRING + r"|LV_SYMBOL_\w+", body)]

    for name, control in [("kb_lc_de", "kb_lc_ctrl"), ("kb_uc_de", "kb_txt_ctrl"),
                          ("kb_caps_de", "kb_txt_ctrl"), ("kb_sym_de", "kb_sym_ctrl_de")]:
        body = re.search(r"static const lv_buttonmatrix_ctrl_t " + control + r"\[\] = \{(.*?)\};", source, re.S)[1]
        controls = [entry for entry in body.split(",") if entry.strip()]
        count = sum(key not in ("", "\n") for key in keys(name))
        if count != len(controls):
            raise ValueError(f"{name}: {count} keys but {len(controls)} controls")
    if not set(keys("kb_sym")).issubset(keys("kb_sym_de")):
        raise ValueError("German keyboard loses original password symbols")
    if not set("äöüßÄÖÜ").issubset(keys("kb_sym_de")):
        raise ValueError("German keyboard is missing umlauts")
    original = keys("kb_lc")
    german = keys("kb_lc_de")
    for index, key in enumerate(original):
        expected = {"y": "z", "z": "y"}.get(key, key)
        if german[index] != expected:
            raise ValueError("German keyboard is not QWERTZ")



if __name__ == "__main__":
    check_catalog_coverage()
    check_keyboard()
    print("PASS: UI translation coverage, keyboard controls, QWERTZ, umlauts and password symbols")
