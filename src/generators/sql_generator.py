"""SQL oluşturucu – tablo oluşturma ve veri INSERT SQL'leri üretir.

Desteklenen motorlar: SQLite, PostgreSQL, MySQL, MSSQL
Tablo yoksa oluşturulur (IF NOT EXISTS), varsa dokunulmaz.
"""


def _esc(s):
    """SQL string escape – tek tırnağı çiftler."""
    return s.replace("'", "''")


def gen_sql(iller, ilceler, extra_ilceler, mahalleler, cfg, engine):
    """Tüm verileri SQL INSERT cümlelerine dönüştürür."""
    lines = []

    def qt(n):
        return f"[{n}]" if engine == "MSSQL" else f'"{n}"'

    def create_tbl(tbl_name, col_defs):
        inner = ",\n".join(f"  {c}" for c in col_defs)
        if engine == "MSSQL":
            return (f"IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='{tbl_name}' AND xtype='U')\n"
                    f"CREATE TABLE [{tbl_name}] (\n{inner}\n)")
        return f'CREATE TABLE IF NOT EXISTS "{tbl_name}" (\n{inner}\n)'

    pk = "INTEGER" if engine == "SQLite" else "INT"

    il_t = cfg['il_tablo'];       il_id = cfg['il_id_col'];    il_ad = cfg['il_ad_col']
    ilce_t = cfg['ilce_tablo'];   ilce_id = cfg['ilce_id_col']; ilce_ad = cfg['ilce_ad_col']
    ilce_fk = cfg['ilce_il_fk']
    mah_t = cfg['mah_tablo'];     mah_id = cfg['mah_id_col'];  mah_ad = cfg['mah_ad_col']
    mah_ifk = cfg['mah_il_fk'];   mah_cfk = cfg['mah_ilce_fk']

    def str_type(t, l, null):
        return f"{t}({l}) {'NULL' if null else 'NOT NULL'}"

    def int_null(null):
        return "INT NULL" if null else "INT NOT NULL"

    il_ad_type = str_type(cfg['il_ad_type'], cfg['il_ad_len'], cfg['il_ad_null'])
    ilce_ad_type = str_type(cfg['ilce_ad_type'], cfg['ilce_ad_len'], cfg['ilce_ad_null'])
    ilce_fk_type = int_null(cfg['ilce_ilfk_null'])
    mah_ad_type = str_type(cfg['mah_ad_type'], cfg['mah_ad_len'], cfg['mah_ad_null'])
    mah_ifk_type = int_null(cfg['mah_ilfk_null'])
    mah_cfk_type = int_null(cfg['mah_cfk_null'])

    # IL
    lines += [create_tbl(il_t, [
        f"{qt(il_id)} {pk} PRIMARY KEY",
        f"{qt(il_ad)} {il_ad_type}"
    ]) + ";\n"]
    for rid, isim in iller:
        lines.append(
            f"INSERT INTO {qt(il_t)} ({qt(il_id)}, {qt(il_ad)}) "
            f"VALUES ({rid}, '{_esc(isim)}');")
    lines.append("")

    # ILCE
    lines += [create_tbl(ilce_t, [
        f"{qt(ilce_id)} {pk} PRIMARY KEY",
        f"{qt(ilce_ad)} {ilce_ad_type}",
        f"{qt(ilce_fk)} {ilce_fk_type}",
        f"FOREIGN KEY ({qt(ilce_fk)}) REFERENCES {qt(il_t)}({qt(il_id)})"
    ]) + ";\n"]
    if extra_ilceler:
        lines.append("-- Otomatik oluşturulan İl Merkezi ilçeleri")
        for rid, isim, fil_id in extra_ilceler:
            lines.append(
                f"INSERT INTO {qt(ilce_t)} ({qt(ilce_id)}, {qt(ilce_ad)}, {qt(ilce_fk)}) "
                f"VALUES ({rid}, '{_esc(isim)}', {fil_id});")
        lines.append("")
    for rid, isim, fil_id in ilceler:
        lines.append(
            f"INSERT INTO {qt(ilce_t)} ({qt(ilce_id)}, {qt(ilce_ad)}, {qt(ilce_fk)}) "
            f"VALUES ({rid}, '{_esc(isim)}', {fil_id});")
    lines.append("")

    # MAHALLE
    lines += [create_tbl(mah_t, [
        f"{qt(mah_id)} {pk} PRIMARY KEY",
        f"{qt(mah_ad)} {mah_ad_type}",
        f"{qt(mah_ifk)} {mah_ifk_type}",
        f"{qt(mah_cfk)} {mah_cfk_type}",
        f"FOREIGN KEY ({qt(mah_ifk)}) REFERENCES {qt(il_t)}({qt(il_id)})",
        f"FOREIGN KEY ({qt(mah_cfk)}) REFERENCES {qt(ilce_t)}({qt(ilce_id)})"
    ]) + ";\n"]
    for rid, isim, il_v, ilce_v in mahalleler:
        iv = il_v if il_v is not None else "NULL"
        cv = ilce_v if ilce_v is not None else "NULL"
        lines.append(
            f"INSERT INTO {qt(mah_t)} ({qt(mah_id)}, {qt(mah_ad)}, {qt(mah_ifk)}, {qt(mah_cfk)}) "
            f"VALUES ({rid}, '{_esc(isim)}', {iv}, {cv});")

    return "\n".join(lines)
