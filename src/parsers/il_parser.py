"""İl verisi ayrıştırıcı."""

from .excel_reader import open_worksheet, col_idx


def parse_il(filepath, start_row, col_letter):
    """Excel dosyasından il listesini okur.

    Döndürür:
        [(id, il_adı), ...]
    """
    ws = open_worksheet(filepath)
    c = col_idx(col_letter)
    result = []
    idx = 1
    for row in ws.iter_rows(min_row=start_row):
        val = row[c - 1].value
        if val is None:
            break
        val = str(val).strip()
        if val:
            result.append((idx, val))
            idx += 1
    return result
