"""
Office controller — controls Word, Excel, and PowerPoint via Windows COM automation.
Requires Microsoft Office to be installed.

Usage:
    w = WordController()
    w.bold()
    w.go_to_page(3)

    e = ExcelController()
    e.go_to_cell("A5")
    e.enter_value("250000")

    p = PowerPointController()
    p.next_slide()
"""

from loguru import logger


def _get_com(app_name: str):
    """Get or attach to a running Office COM application."""
    import win32com.client
    try:
        return win32com.client.GetActiveObject(app_name)
    except Exception:
        # Not running — launch it
        obj = win32com.client.Dispatch(app_name)
        obj.Visible = True
        return obj


# ── Microsoft Word ──────────────────────────────────────────────────────────────

class WordController:
    @property
    def _app(self):
        return _get_com("Word.Application")

    def new_document(self) -> str:
        self._app.Documents.Add()
        return "New Word document created"

    def bold(self) -> str:
        sel = self._app.Selection
        sel.Font.Bold = not bool(sel.Font.Bold)
        return "Bold toggled"

    def italic(self) -> str:
        sel = self._app.Selection
        sel.Font.Italic = not bool(sel.Font.Italic)
        return "Italic toggled"

    def underline(self) -> str:
        sel = self._app.Selection
        # wdUnderlineSingle = 1
        current = sel.Font.Underline
        sel.Font.Underline = 0 if current else 1
        return "Underline toggled"

    def insert_heading(self) -> str:
        sel = self._app.Selection
        # wdStyleHeading1 = -2
        sel.Style = self._app.ActiveDocument.Styles(-2)
        return "Heading 1 applied"

    def insert_bullet(self) -> str:
        sel = self._app.Selection
        sel.Range.ListFormat.ApplyListTemplate(
            self._app.ActiveDocument.ListTemplates(1)
        )
        return "Bullet list applied"

    def align(self, align: str) -> str:
        sel = self._app.Selection
        alignments = {
            "left":   0,  # wdAlignParagraphLeft
            "center": 1,  # wdAlignParagraphCenter
            "right":  2,  # wdAlignParagraphRight
            "justify": 3, # wdAlignParagraphJustify
        }
        sel.ParagraphFormat.Alignment = alignments.get(align, 0)
        return f"Text aligned {align}"

    def go_to_page(self, page: int | str) -> str:
        # wdGoToPage=1, wdGoToAbsolute=1
        self._app.Selection.GoTo(What=1, Which=1, Count=int(page))
        return f"Jumped to page {page}"

    def save(self) -> str:
        self._app.ActiveDocument.Save()
        return "Document saved"

    def type_text(self, text: str) -> str:
        self._app.Selection.TypeText(text)
        return f"Typed: {text}"


# ── Microsoft Excel ─────────────────────────────────────────────────────────────

class ExcelController:
    @property
    def _app(self):
        return _get_com("Excel.Application")

    def go_to_cell(self, cell: str) -> str:
        """Navigate to a cell reference, e.g. 'A5', 'B12'."""
        self._app.ActiveSheet.Range(cell.upper()).Select()
        return f"Navigated to cell {cell.upper()}"

    def enter_value(self, value: str) -> str:
        """Enter a value into the currently selected cell."""
        try:
            # Try numeric first
            self._app.ActiveCell.Value = float(value.replace(",", ""))
        except ValueError:
            self._app.ActiveCell.Value = value
        return f"Entered: {value}"

    def insert_row(self) -> str:
        self._app.Selection.EntireRow.Insert()
        return "Row inserted"

    def insert_column(self) -> str:
        self._app.Selection.EntireColumn.Insert()
        return "Column inserted"

    def delete_row(self) -> str:
        self._app.Selection.EntireRow.Delete()
        return "Row deleted"

    def next_sheet(self) -> str:
        sheets = self._app.ActiveWorkbook.Sheets
        current_idx = self._app.ActiveSheet.Index
        if current_idx < sheets.Count:
            sheets(current_idx + 1).Activate()
        return "Next sheet"

    def prev_sheet(self) -> str:
        current_idx = self._app.ActiveSheet.Index
        if current_idx > 1:
            self._app.ActiveWorkbook.Sheets(current_idx - 1).Activate()
        return "Previous sheet"

    def new_sheet(self) -> str:
        sheets = self._app.ActiveWorkbook.Sheets
        sheets.Add(After=self._app.ActiveSheet)
        return "New sheet added"

    def save(self) -> str:
        self._app.ActiveWorkbook.Save()
        return "Workbook saved"


# ── Microsoft PowerPoint ────────────────────────────────────────────────────────

class PowerPointController:
    @property
    def _app(self):
        return _get_com("PowerPoint.Application")

    def next_slide(self) -> str:
        try:
            view = self._app.ActivePresentation.SlideShowWindow.View
            view.Next()
            return "Next slide"
        except Exception:
            # Not in slideshow — advance in editing view
            import win32com.client
            pres = self._app.ActivePresentation
            current = self._app.ActiveWindow.View.Slide.SlideIndex
            if current < pres.Slides.Count:
                self._app.ActiveWindow.View.GotoSlide(current + 1)
            return "Next slide"

    def prev_slide(self) -> str:
        try:
            view = self._app.ActivePresentation.SlideShowWindow.View
            view.Previous()
            return "Previous slide"
        except Exception:
            import win32com.client
            current = self._app.ActiveWindow.View.Slide.SlideIndex
            if current > 1:
                self._app.ActiveWindow.View.GotoSlide(current - 1)
            return "Previous slide"

    def add_slide(self) -> str:
        slides = self._app.ActivePresentation.Slides
        new_slide = slides.Add(slides.Count + 1, 1)  # ppLayoutBlank = 12, ppLayoutTitle = 1
        self._app.ActiveWindow.View.GotoSlide(new_slide.SlideIndex)
        return f"Slide {new_slide.SlideIndex} added"

    def start_slideshow(self) -> str:
        self._app.ActivePresentation.SlideShowSettings.Run()
        return "Slideshow started"

    def end_slideshow(self) -> str:
        try:
            self._app.ActivePresentation.SlideShowWindow.View.Exit()
        except Exception:
            import pyautogui
            pyautogui.press("escape")
        return "Slideshow ended"

    def save(self) -> str:
        self._app.ActivePresentation.Save()
        return "Presentation saved"
