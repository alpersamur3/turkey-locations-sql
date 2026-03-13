"""Excel dosya okuyucu – .xls ve .xlsx/.xlsm destekler."""

import os
from ..deps import openpyxl, xlrd


def col_idx(letter):
    """Sütun harfini indekse çevirir (A=1, B=2, …)."""
    return openpyxl.utils.column_index_from_string(letter.strip().upper())


def open_worksheet(filepath):
    """Excel dosyasını açar, birinci sayfayı worksheet nesnesi olarak döndürür."""
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".xls":
        return _open_xls(filepath)
    return openpyxl.load_workbook(filepath, data_only=True).active


# ── .xls uyumluluk katmanı ──────────────────────

def _open_xls(filepath):
    book = xlrd.open_workbook(filepath)
    sheet = book.sheet_by_index(0)

    class _Cell:
        def __init__(self, v):
            self.value = v

    class _WS:
        def __init__(self, s):
            self._s = s
            self.max_row = s.nrows
            self.max_column = s.ncols

        def cell(self, row, column):
            try:
                v = self._s.cell_value(row - 1, column - 1)
                return _Cell(v if v != "" else None)
            except IndexError:
                return _Cell(None)

        def iter_rows(self, min_row=1):
            for r in range(min_row - 1, self._s.nrows):
                yield [_Cell(self._s.cell_value(r, c))
                       for c in range(self._s.ncols)]

    return _WS(sheet)
