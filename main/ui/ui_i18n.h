#pragma once
/* UI-only lookup. Unknown text is returned unchanged. Results live in flash. */
const char *ui_tr(const char *english);
void ui_set_language(int language); /* 0 English, 1 Deutsch; call with LVGL locked */
