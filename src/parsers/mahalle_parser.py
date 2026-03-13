"""Mahalle verisi ayrıştırıcı."""

from .excel_reader import open_worksheet, col_idx
from ..utils import tr_title


def parse_mahalle(filepath, il_listesi, ilce_listesi,
                  start_row=14, d_col="D", f_col="F"):
    """Mahalle dosyasını okur.

    Normal:   ADANA -> YÜREĞİR -> YÜREĞİR-İLÇE MERKEZİ   (3 parça)
    Anormal:  ADIYAMAN -> ADIYAMAN-İL MERKEZİ              (2 parça, ilçe yok)

    Anormal durumda veya ilçe eşleşemediğinde "{şehirAdı} İl Merkezi" adında
    eksik bir ilçe otomatik oluşturulur.

    Döndürür:
        mahalleler   : [(m_id, adi, il_id, ilce_id), ...]
        extra_ilceler: [(ilce_id, adi, il_id), ...]   ← SQL'e eklenmesi gereken yeni ilçeler
    """
    ws = open_worksheet(filepath)
    D = col_idx(d_col)
    F = col_idx(f_col)
    il_map = {il[1].upper(): il[0] for il in il_listesi}

    # Mevcut ilçe haritası  {(il_id, ilce_adi_upper): ilce_id}
    ilce_map = {(ilce[2], ilce[1].upper()): ilce[0] for ilce in ilce_listesi}

    # Yeni oluşturulacak il-merkezi ilçeleri için başlangıç id'si
    next_ilce_id = max((ilce[0] for ilce in ilce_listesi), default=0) + 1

    # Hangi il için il-merkezi ilçesi zaten oluşturuldu  {il_id: ilce_id}
    il_merkezi_created = {}

    extra_ilceler = []
    mahalleler = []
    m_id = 1

    for r in range(start_row, ws.max_row + 1):
        adi = ws.cell(row=r, column=D).value
        baglanti = ws.cell(row=r, column=F).value
        if adi is None:
            break
        adi = str(adi).strip()
        if not adi:
            continue

        il_id = ilce_id = None

        if baglanti:
            parts = [p.strip() for p in str(baglanti).split('->')]

            if len(parts) >= 3:
                # Normal: İL -> İLÇE -> TİP
                il_id = il_map.get(parts[0].upper())
                if il_id is not None:
                    ilce_id = ilce_map.get((il_id, parts[1].upper()))

            elif len(parts) == 2:
                # Anormal: İL -> {ŞEHİR}-İL MERKEZİ  (ilçe yok, direkt il merkezi)
                il_adi_up = parts[0].upper()
                il_id = il_map.get(il_adi_up)

                if il_id is not None:
                    if il_id in il_merkezi_created:
                        ilce_id = il_merkezi_created[il_id]
                    else:
                        ilce_id, next_ilce_id = _get_or_create_il_merkezi(
                            il_id, il_listesi, ilce_map, il_merkezi_created,
                            extra_ilceler, next_ilce_id, parts[0])

            # Fallback: il_id bulundu ama ilce_id hâlâ None ise, İl Merkezi ilçesi oluştur/kullan
            if il_id is not None and ilce_id is None:
                if il_id in il_merkezi_created:
                    ilce_id = il_merkezi_created[il_id]
                else:
                    ilce_id, next_ilce_id = _get_or_create_il_merkezi(
                        il_id, il_listesi, ilce_map, il_merkezi_created,
                        extra_ilceler, next_ilce_id, parts[0])

        mahalleler.append((m_id, adi, il_id, ilce_id))
        m_id += 1

    return mahalleler, extra_ilceler


def _get_or_create_il_merkezi(il_id, il_listesi, ilce_map,
                               il_merkezi_created, extra_ilceler,
                               next_ilce_id, fallback_name):
    """İl Merkezi ilçesini bulur veya oluşturur. (ilce_id, next_ilce_id) döndürür."""
    il_adi_gercek = next(
        (il[1] for il in il_listesi if il[0] == il_id), fallback_name)
    yeni_ilce_adi = f"{tr_title(il_adi_gercek)} İl Merkezi"

    existing = ilce_map.get((il_id, yeni_ilce_adi.upper()))
    if existing:
        ilce_id = existing
    else:
        ilce_id = next_ilce_id
        next_ilce_id += 1
        extra_ilceler.append((ilce_id, yeni_ilce_adi, il_id))
        ilce_map[(il_id, yeni_ilce_adi.upper())] = ilce_id

    il_merkezi_created[il_id] = ilce_id
    return ilce_id, next_ilce_id
