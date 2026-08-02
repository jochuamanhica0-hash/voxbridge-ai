"""
Command registry — all recognized voice commands in English and Mandarin.

Structure per command:
  "trigger phrase": {
      "action":      str  — the method to call on the relevant controller
      "controller":  str  — "system" | "office" | "ui" | "dictation"
      "args":        dict — static arguments passed to the action method
      "confirm":     bool — whether to ask for confirmation before executing (destructive actions)
  }

Intent parsing looks up exact matches first, then fuzzy matches.
If no command matches, the utterance is routed to DictationController.
"""

COMMANDS: dict[str, dict] = {

    # ── Application Launch ─────────────────────────────────────────────────────
    "open browser":        {"action": "open_app", "controller": "system", "args": {"app": "chrome"}},
    "open chrome":         {"action": "open_app", "controller": "system", "args": {"app": "chrome"}},
    "open firefox":        {"action": "open_app", "controller": "system", "args": {"app": "firefox"}},
    "open notepad":        {"action": "open_app", "controller": "system", "args": {"app": "notepad"}},
    "open word":           {"action": "open_app", "controller": "system", "args": {"app": "winword"}},
    "open excel":          {"action": "open_app", "controller": "system", "args": {"app": "excel"}},
    "open powerpoint":     {"action": "open_app", "controller": "system", "args": {"app": "powerpnt"}},
    "open file explorer":  {"action": "open_app", "controller": "system", "args": {"app": "explorer"}},
    "open calculator":     {"action": "open_app", "controller": "system", "args": {"app": "calc"}},
    "open settings":       {"action": "open_app", "controller": "system", "args": {"app": "ms-settings:"}},
    "open task manager":   {"action": "open_app", "controller": "system", "args": {"app": "taskmgr"}},
    "open terminal":       {"action": "open_app", "controller": "system", "args": {"app": "wt"}},

    # Mandarin equivalents
    "打开浏览器":           {"action": "open_app", "controller": "system", "args": {"app": "chrome"}},
    "打开记事本":           {"action": "open_app", "controller": "system", "args": {"app": "notepad"}},
    "打开Word":            {"action": "open_app", "controller": "system", "args": {"app": "winword"}},
    "打开Excel":           {"action": "open_app", "controller": "system", "args": {"app": "excel"}},
    "打开PPT":             {"action": "open_app", "controller": "system", "args": {"app": "powerpnt"}},
    "打开文件管理器":       {"action": "open_app", "controller": "system", "args": {"app": "explorer"}},
    "打开计算器":           {"action": "open_app", "controller": "system", "args": {"app": "calc"}},

    # ── Window Management ─────────────────────────────────────────────────────
    "minimize window":     {"action": "minimize_window", "controller": "system", "args": {}},
    "maximize window":     {"action": "maximize_window", "controller": "system", "args": {}},
    "close window":        {"action": "close_window",    "controller": "system", "args": {}, "confirm": True},
    "switch window":       {"action": "switch_window",   "controller": "system", "args": {}},
    "next window":         {"action": "next_window",     "controller": "system", "args": {}},
    "snap left":           {"action": "snap_left",       "controller": "system", "args": {}},
    "snap right":          {"action": "snap_right",      "controller": "system", "args": {}},

    "最小化":              {"action": "minimize_window", "controller": "system", "args": {}},
    "最大化":              {"action": "maximize_window", "controller": "system", "args": {}},
    "关闭窗口":            {"action": "close_window",    "controller": "system", "args": {}, "confirm": True},
    "切换窗口":            {"action": "switch_window",   "controller": "system", "args": {}},

    # ── Tab Navigation ─────────────────────────────────────────────────────────
    "next tab":            {"action": "next_tab",       "controller": "system", "args": {}},
    "previous tab":        {"action": "prev_tab",       "controller": "system", "args": {}},
    "close tab":           {"action": "close_tab",      "controller": "system", "args": {}},
    "new tab":             {"action": "new_tab",        "controller": "system", "args": {}},
    "reopen tab":          {"action": "reopen_tab",     "controller": "system", "args": {}},

    "下一个标签":           {"action": "next_tab",       "controller": "system", "args": {}},
    "上一个标签":           {"action": "prev_tab",       "controller": "system", "args": {}},
    "关闭标签":             {"action": "close_tab",      "controller": "system", "args": {}},
    "新建标签":             {"action": "new_tab",        "controller": "system", "args": {}},

    # ── Scrolling ──────────────────────────────────────────────────────────────
    "scroll down":         {"action": "scroll", "controller": "system", "args": {"direction": "down", "amount": 3}},
    "scroll up":           {"action": "scroll", "controller": "system", "args": {"direction": "up",   "amount": 3}},
    "scroll to top":       {"action": "scroll", "controller": "system", "args": {"direction": "top",  "amount": 0}},
    "scroll to bottom":    {"action": "scroll", "controller": "system", "args": {"direction": "bottom", "amount": 0}},
    "page down":           {"action": "press_key", "controller": "system", "args": {"key": "pagedown"}},
    "page up":             {"action": "press_key", "controller": "system", "args": {"key": "pageup"}},

    "向下滚动":             {"action": "scroll", "controller": "system", "args": {"direction": "down", "amount": 3}},
    "向上滚动":             {"action": "scroll", "controller": "system", "args": {"direction": "up",   "amount": 3}},

    # ── Mouse ──────────────────────────────────────────────────────────────────
    "click":               {"action": "click",        "controller": "system", "args": {"button": "left"}},
    "right click":         {"action": "click",        "controller": "system", "args": {"button": "right"}},
    "double click":        {"action": "double_click", "controller": "system", "args": {}},

    "点击":                {"action": "click",        "controller": "system", "args": {"button": "left"}},
    "右键":                {"action": "click",        "controller": "system", "args": {"button": "right"}},
    "双击":                {"action": "double_click", "controller": "system", "args": {}},

    # ── Volume ─────────────────────────────────────────────────────────────────
    "volume up":           {"action": "volume_change", "controller": "system", "args": {"delta": +10}},
    "volume down":         {"action": "volume_change", "controller": "system", "args": {"delta": -10}},
    "louder":              {"action": "volume_change", "controller": "system", "args": {"delta": +10}},
    "quieter":             {"action": "volume_change", "controller": "system", "args": {"delta": -10}},
    "mute":                {"action": "volume_mute",   "controller": "system", "args": {}},
    "unmute":              {"action": "volume_mute",   "controller": "system", "args": {}},

    "音量增大":             {"action": "volume_change", "controller": "system", "args": {"delta": +10}},
    "音量减小":             {"action": "volume_change", "controller": "system", "args": {"delta": -10}},
    "静音":                {"action": "volume_mute",   "controller": "system", "args": {}},

    # ── System ─────────────────────────────────────────────────────────────────
    "screenshot":          {"action": "screenshot",  "controller": "system", "args": {}},
    "take screenshot":     {"action": "screenshot",  "controller": "system", "args": {}},
    "lock screen":         {"action": "lock_screen", "controller": "system", "args": {}},
    "sleep":               {"action": "sleep_pc",    "controller": "system", "args": {}, "confirm": True},
    "go back":             {"action": "press_key",   "controller": "system", "args": {"key": "alt+left"}},
    "go forward":          {"action": "press_key",   "controller": "system", "args": {"key": "alt+right"}},
    "select all":          {"action": "press_key",   "controller": "system", "args": {"key": "ctrl+a"}},
    "copy":                {"action": "press_key",   "controller": "system", "args": {"key": "ctrl+c"}},
    "paste":               {"action": "press_key",   "controller": "system", "args": {"key": "ctrl+v"}},
    "cut":                 {"action": "press_key",   "controller": "system", "args": {"key": "ctrl+x"}},
    "undo":                {"action": "press_key",   "controller": "system", "args": {"key": "ctrl+z"}},
    "redo":                {"action": "press_key",   "controller": "system", "args": {"key": "ctrl+y"}},
    "save":                {"action": "press_key",   "controller": "system", "args": {"key": "ctrl+s"}},
    "save file":           {"action": "press_key",   "controller": "system", "args": {"key": "ctrl+s"}},
    "press enter":         {"action": "press_key",   "controller": "system", "args": {"key": "enter"}},
    "press escape":        {"action": "press_key",   "controller": "system", "args": {"key": "escape"}},
    "press tab":           {"action": "press_key",   "controller": "system", "args": {"key": "tab"}},
    "press delete":        {"action": "press_key",   "controller": "system", "args": {"key": "delete"}},
    "press backspace":     {"action": "press_key",   "controller": "system", "args": {"key": "backspace"}},
    "search":              {"action": "press_key",   "controller": "system", "args": {"key": "ctrl+f"}},

    "截图":                {"action": "screenshot",  "controller": "system", "args": {}},
    "锁定屏幕":             {"action": "lock_screen", "controller": "system", "args": {}},
    "返回":                {"action": "press_key",   "controller": "system", "args": {"key": "alt+left"}},
    "全选":                {"action": "press_key",   "controller": "system", "args": {"key": "ctrl+a"}},
    "复制":                {"action": "press_key",   "controller": "system", "args": {"key": "ctrl+c"}},
    "粘贴":                {"action": "press_key",   "controller": "system", "args": {"key": "ctrl+v"}},
    "撤销":                {"action": "press_key",   "controller": "system", "args": {"key": "ctrl+z"}},
    "保存":                {"action": "press_key",   "controller": "system", "args": {"key": "ctrl+s"}},
    "搜索":                {"action": "press_key",   "controller": "system", "args": {"key": "ctrl+f"}},

    # ── Microsoft Word ─────────────────────────────────────────────────────────
    "new document":        {"action": "new_document",   "controller": "office_word", "args": {}},
    "bold":                {"action": "bold",           "controller": "office_word", "args": {}},
    "bold this":           {"action": "bold",           "controller": "office_word", "args": {}},
    "italic":              {"action": "italic",         "controller": "office_word", "args": {}},
    "underline":           {"action": "underline",      "controller": "office_word", "args": {}},
    "insert heading":      {"action": "insert_heading", "controller": "office_word", "args": {}},
    "insert bullet":       {"action": "insert_bullet",  "controller": "office_word", "args": {}},
    "align left":          {"action": "align",          "controller": "office_word", "args": {"align": "left"}},
    "align right":         {"action": "align",          "controller": "office_word", "args": {"align": "right"}},
    "align center":        {"action": "align",          "controller": "office_word", "args": {"align": "center"}},

    "新建文档":             {"action": "new_document",   "controller": "office_word", "args": {}},
    "加粗":                {"action": "bold",           "controller": "office_word", "args": {}},
    "斜体":                {"action": "italic",         "controller": "office_word", "args": {}},
    "下划线":               {"action": "underline",      "controller": "office_word", "args": {}},

    # ── Microsoft Excel ────────────────────────────────────────────────────────
    "next sheet":          {"action": "next_sheet",    "controller": "office_excel", "args": {}},
    "previous sheet":      {"action": "prev_sheet",    "controller": "office_excel", "args": {}},
    "new sheet":           {"action": "new_sheet",     "controller": "office_excel", "args": {}},
    "insert row":          {"action": "insert_row",    "controller": "office_excel", "args": {}},
    "insert column":       {"action": "insert_column", "controller": "office_excel", "args": {}},
    "delete row":          {"action": "delete_row",    "controller": "office_excel", "args": {}, "confirm": True},

    "下一个工作表":          {"action": "next_sheet",    "controller": "office_excel", "args": {}},
    "上一个工作表":          {"action": "prev_sheet",    "controller": "office_excel", "args": {}},
    "插入行":               {"action": "insert_row",    "controller": "office_excel", "args": {}},
    "插入列":               {"action": "insert_column", "controller": "office_excel", "args": {}},

    # ── Microsoft PowerPoint ──────────────────────────────────────────────────
    "next slide":          {"action": "next_slide",       "controller": "office_ppt", "args": {}},
    "previous slide":      {"action": "prev_slide",       "controller": "office_ppt", "args": {}},
    "add slide":           {"action": "add_slide",        "controller": "office_ppt", "args": {}},
    "start slideshow":     {"action": "start_slideshow",  "controller": "office_ppt", "args": {}},
    "end slideshow":       {"action": "end_slideshow",    "controller": "office_ppt", "args": {}},

    "下一张幻灯片":          {"action": "next_slide",       "controller": "office_ppt", "args": {}},
    "上一张幻灯片":          {"action": "prev_slide",       "controller": "office_ppt", "args": {}},
    "开始放映":             {"action": "start_slideshow",  "controller": "office_ppt", "args": {}},
    "结束放映":             {"action": "end_slideshow",    "controller": "office_ppt", "args": {}},

    # ── Web Browsing ───────────────────────────────────────────────────────────
    "refresh":             {"action": "press_key", "controller": "system", "args": {"key": "f5"}},
    "new window":          {"action": "press_key", "controller": "system", "args": {"key": "ctrl+n"}},
    "bookmark this":       {"action": "press_key", "controller": "system", "args": {"key": "ctrl+d"}},
    "open address bar":    {"action": "press_key", "controller": "system", "args": {"key": "ctrl+l"}},
    "zoom in":             {"action": "press_key", "controller": "system", "args": {"key": "ctrl+="}},
    "zoom out":            {"action": "press_key", "controller": "system", "args": {"key": "ctrl+-"}},
}


# Commands that require a dynamic argument extracted from the utterance
# e.g. "go to cell A5" -> controller=office_excel, action=go_to_cell, arg=cell_ref="A5"
# These are handled separately by IntentParser._extract_dynamic_commands()
DYNAMIC_COMMAND_PATTERNS = [
    {
        "pattern": r"go to cell ([A-Za-z]+\d+)",
        "action": "go_to_cell",
        "controller": "office_excel",
        "arg_name": "cell",
        "group": 1,
    },
    {
        "pattern": r"enter (?:value\s+)?(.+)",
        "action": "enter_value",
        "controller": "office_excel",
        "arg_name": "value",
        "group": 1,
    },
    {
        "pattern": r"go to page (\d+)",
        "action": "go_to_page",
        "controller": "office_word",
        "arg_name": "page",
        "group": 1,
    },
    {
        "pattern": r"(?:click|press) (?:the\s+)?(.+)",
        "action": "click_by_label",
        "controller": "ui",
        "arg_name": "label",
        "group": 1,
    },
    {
        "pattern": r"type (.+)",
        "action": "dictate",
        "controller": "dictation",
        "arg_name": "text",
        "group": 1,
    },
    {
        "pattern": r"输入(.+)",
        "action": "dictate",
        "controller": "dictation",
        "arg_name": "text",
        "group": 1,
    },
    {
        "pattern": r"前往第(\d+)页",
        "action": "go_to_page",
        "controller": "office_word",
        "arg_name": "page",
        "group": 1,
    },
    {
        "pattern": r"前往单元格([A-Za-z]+\d+)",
        "action": "go_to_cell",
        "controller": "office_excel",
        "arg_name": "cell",
        "group": 1,
    },
]
