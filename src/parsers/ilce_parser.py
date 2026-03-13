"""İlçe verisi ayrıştırıcı."""

import re
from .excel_reader import open_worksheet, col_idx


def parse_ilce(filepath, il_listesi, expected_counts_col="M"):
    """Excel dosyasından ilçe listesini okur.

    Döndürür:
        [(ilce_id, ilce_adı, il_id), ...]
    """
    ws = open_worksheet(filepath)
    il_map = {il[1].upper(): il[0] for il in il_listesi}
    B_COL = 2
    ILCE_COLS = [2, 6, 11, 16]
    EXP_COL = col_idx(expected_counts_col)
    max_row = ws.max_row

    il_rows = {}
    for r in range(1, max_row + 1):
        v = ws.cell(row=r, column=B_COL).value
        if v is not None:
            vup = str(v).strip().upper()
            if vup in il_map:
                il_rows[vup] = r

    ilceler = []
    ilce_id = 1

    for il_adi_up, il_row in il_rows.items():
        il_id = il_map[il_adi_up]
        exp_cell = ws.cell(row=il_row, column=EXP_COL).value
        expected_count = None
        if exp_cell:
            m = re.search(r'(\d+)', str(exp_cell))
            if m:
                expected_count = int(m.group(1))

        start_r = il_row + 3
        end_r = max_row
        for other_row in il_rows.values():
            if other_row > il_row:
                end_r = min(end_r, other_row - 1)

        collected = []
        r = start_r
        while r <= end_r:
            for c in ILCE_COLS:
                v = ws.cell(row=r, column=c).value
                if v is not None:
                    vs = str(v).strip()
                    if vs and vs.upper() not in il_map:
                        collected.append(vs)
            r += 1

        for isim in collected:
            ilceler.append((ilce_id, isim, il_id))
            ilce_id += 1

    return ilceler
