# Interface languages

Choose **Settings → Display → Language** or **Einstellungen → Anzeige → Sprache**.
English and Deutsch are available. The language changes immediately and is saved
in NVS (`cfg/lang`); changing it does not change WLAN or printer configuration.
English remains the default on every board when no language preference is stored.

German selects QWERTZ. Umlauts and ß are on the symbol page (`1#`); all original
ASCII symbols remain available for passwords. Numeric input retains a decimal
point, as required by the existing firmware and printer commands.

Translations apply to interface labels and local status descriptions. Printer
names, hostnames, file paths, macros, G-code, API/JSON keys and external content
(e.g. Moonraker errors, console output and GitHub release notes) retain their
original values. Unknown strings fall back to English.

## Maintaining translations

Edit `main/ui/locales/de.json`, then run:

```sh
python tools/gen_translations.py
python tools/gen_translations.py --check
python tools/check_ui_localization.py
```

The generated `ui_i18n_catalog.inc` is committed. `ui_tr()` looks up immutable
strings in flash. Place `ui_tr()` at UI output sites and around format strings;
do not use translated strings as protocol values or stored identifiers.
The generator preserves icon prefixes, whitespace and dropdown item ordering.
It checks printf placeholders. The additional check covers constant lookup
coverage, keyboard key/control counts, QWERTZ and retained password symbols.
CI runs both checks before building firmware.

Button matrices own their translated pointer maps until deletion. A language
change rebuilds the interface after the current dropdown event has returned.
Serial diagnostic: `lang`, `lang en`, `lang de`.

Hardware acceptance: switch English/German in Settings, check confirmation
buttons and numeric input, type umlauts on the symbol page, restart and verify
that the selected language persists. Also check long German text on each panel.
