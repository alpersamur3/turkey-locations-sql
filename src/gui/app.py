"""Ana uygulama penceresi – Excel → SQL Aktarıcı GUI."""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading

from .constants import DB_ENGINES, ALL_TYPES
from ..parsers import parse_il, parse_ilce, parse_mahalle
from ..generators import gen_sql
from ..db import push_to_db


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Excel → SQL Aktarıcı  v4")
        self.minsize(1060, 800)
        self.resizable(True, True)

        self.iller = []
        self.ilceler = []
        self.mahalleler = []
        self.extra_ilceler = []
        self.sql_text = ""

        self._init_vars()
        self._build_ui()

    # ── DEĞIŞKENLER ────────────────────────────
    def _init_vars(self):
        self.il_path = tk.StringVar()
        self.il_start = tk.IntVar(value=13)
        self.il_col = tk.StringVar(value="C")
        self.ilce_path = tk.StringVar()
        self.ilce_exp_col = tk.StringVar(value="M")
        self.mah_path = tk.StringVar()
        self.mah_start = tk.IntVar(value=14)
        self.mah_d = tk.StringVar(value="D")
        self.mah_f = tk.StringVar(value="F")
        self.engine = tk.StringVar(value="MSSQL")
        self.conn_str = tk.StringVar()

        # İl tablosu
        self.tablo_il = tk.StringVar(value="Iller")
        self.col_il_id = tk.StringVar(value="Id")
        self.type_il_id = tk.StringVar(value="INT")
        self.col_il_ad = tk.StringVar(value="Adi")
        self.type_il_ad = tk.StringVar(value="NVARCHAR")
        self.len_il_ad = tk.IntVar(value=100)
        self.null_il_ad = tk.BooleanVar(value=False)

        # İlçe tablosu
        self.tablo_ilce = tk.StringVar(value="Ilceler")
        self.col_ilce_id = tk.StringVar(value="Id")
        self.type_ilce_id = tk.StringVar(value="INT")
        self.col_ilce_ad = tk.StringVar(value="Adi")
        self.type_ilce_ad = tk.StringVar(value="NVARCHAR")
        self.len_ilce_ad = tk.IntVar(value=100)
        self.null_ilce_ad = tk.BooleanVar(value=False)
        self.col_ilce_ilfk = tk.StringVar(value="IlId")
        self.null_ilce_ilfk = tk.BooleanVar(value=True)

        # Mahalle tablosu
        self.tablo_mah = tk.StringVar(value="Mahalleler")
        self.col_mah_id = tk.StringVar(value="Id")
        self.type_mah_id = tk.StringVar(value="INT")
        self.col_mah_ad = tk.StringVar(value="Adi")
        self.type_mah_ad = tk.StringVar(value="NVARCHAR")
        self.len_mah_ad = tk.IntVar(value=500)
        self.null_mah_ad = tk.BooleanVar(value=False)
        self.col_mah_ilfk = tk.StringVar(value="IlId")
        self.null_mah_ilfk = tk.BooleanVar(value=True)
        self.col_mah_cfk = tk.StringVar(value="IlceId")
        self.null_mah_cfk = tk.BooleanVar(value=True)

    # ── UI ─────────────────────────────────────
    def _build_ui(self):
        nb = ttk.Notebook(self)
        nb.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        self.tab1 = ttk.Frame(nb)
        self.tab2 = ttk.Frame(nb)
        self.tab3 = ttk.Frame(nb)
        self.tab4 = ttk.Frame(nb)

        nb.add(self.tab1, text="  1. Tablo & Kolon Ayarları  ")
        nb.add(self.tab2, text="  2. Dosyalar & Okuma Ayarları  ")
        nb.add(self.tab3, text="  3. Oku / Ön İzleme  ")
        nb.add(self.tab4, text="  4. DB Push  ")

        self._build_tab1()
        self._build_tab2()
        self._build_tab3()
        self._build_tab4()

    # ─ TAB 1 : Tablo & Kolon Ayarları ──────────
    def _build_tab1(self):
        f = self.tab1

        canvas = tk.Canvas(f, borderwidth=0)
        vsb = ttk.Scrollbar(f, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        inner = ttk.Frame(canvas)
        win = canvas.create_window((0, 0), window=inner, anchor="nw")

        def _on_configure(e):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(win, width=canvas.winfo_width())
        inner.bind("<Configure>", _on_configure)
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(win, width=e.width))

        def _scroll(e):
            canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", _scroll)

        # Genel ayarlar
        gen_frm = ttk.LabelFrame(inner, text="Genel Ayarlar")
        gen_frm.grid(row=0, column=0, columnspan=3, sticky="ew", padx=10, pady=8)
        ttk.Label(gen_frm,
                  text="⚠️  Otomatik Artan ID (AUTO INCREMENT) desteklenmez. "
                       "ID'ler 1'den başlayarak manuel atanır.",
                  foreground="#b03a2e"
                  ).grid(row=0, column=0, columnspan=4, sticky="w", padx=8, pady=6)
        ttk.Label(gen_frm, text="SQL Motor:").grid(row=1, column=0, sticky="w", padx=8)
        ttk.Combobox(gen_frm, textvariable=self.engine, values=DB_ENGINES,
                     state="readonly", width=16).grid(row=1, column=1, sticky="w", pady=4)

        PAD = dict(padx=10, pady=6)

        # İl tablosu
        il_frm = ttk.LabelFrame(inner, text="İl Tablosu")
        il_frm.grid(row=1, column=0, sticky="nsew", **PAD)
        self._tablo_block(il_frm, [
            ("Tablo Adı", self.tablo_il, None, None, None, False, False, False),
            None,
            ("── Kolon: ID", None, None, None, None, False, False, False),
            ("  Kolon Adı", self.col_il_id, self.type_il_id, None, None, False, False, True),
            ("── Kolon: Ad", None, None, None, None, False, False, False),
            ("  Kolon Adı", self.col_il_ad, self.type_il_ad, self.len_il_ad, self.null_il_ad, True, True, False),
        ])

        # İlçe tablosu
        ilce_frm = ttk.LabelFrame(inner, text="İlçe Tablosu")
        ilce_frm.grid(row=1, column=1, sticky="nsew", **PAD)
        self._tablo_block(ilce_frm, [
            ("Tablo Adı", self.tablo_ilce, None, None, None, False, False, False),
            None,
            ("── Kolon: ID", None, None, None, None, False, False, False),
            ("  Kolon Adı", self.col_ilce_id, self.type_ilce_id, None, None, False, False, True),
            ("── Kolon: Ad", None, None, None, None, False, False, False),
            ("  Kolon Adı", self.col_ilce_ad, self.type_ilce_ad, self.len_ilce_ad, self.null_ilce_ad, True, True, False),
            ("── Kolon: İl FK", None, None, None, None, False, False, False),
            ("  Kolon Adı", self.col_ilce_ilfk, self.type_ilce_id, None, self.null_ilce_ilfk, False, True, True),
        ])

        # Mahalle tablosu
        mah_frm = ttk.LabelFrame(inner, text="Mahalle Tablosu")
        mah_frm.grid(row=1, column=2, sticky="nsew", **PAD)
        self._tablo_block(mah_frm, [
            ("Tablo Adı", self.tablo_mah, None, None, None, False, False, False),
            None,
            ("── Kolon: ID", None, None, None, None, False, False, False),
            ("  Kolon Adı", self.col_mah_id, self.type_mah_id, None, None, False, False, True),
            ("── Kolon: Ad", None, None, None, None, False, False, False),
            ("  Kolon Adı", self.col_mah_ad, self.type_mah_ad, self.len_mah_ad, self.null_mah_ad, True, True, False),
            ("── Kolon: İl FK", None, None, None, None, False, False, False),
            ("  Kolon Adı", self.col_mah_ilfk, self.type_mah_id, None, self.null_mah_ilfk, False, True, True),
            ("── Kolon: İlçe FK", None, None, None, None, False, False, False),
            ("  Kolon Adı", self.col_mah_cfk, self.type_mah_id, None, self.null_mah_cfk, False, True, True),
        ])

        inner.columnconfigure(0, weight=1)
        inner.columnconfigure(1, weight=1)
        inner.columnconfigure(2, weight=1)

        # Canlı şema
        schema_frm = ttk.LabelFrame(inner, text="Şema Önizlemesi  (canlı)")
        schema_frm.grid(row=2, column=0, columnspan=3, sticky="ew", padx=10, pady=8)
        self.schema_lbl = ttk.Label(schema_frm, font=("Courier New", 9),
                                    justify="left", foreground="#154360")
        self.schema_lbl.pack(anchor="w", padx=10, pady=8)

        watch = [
            self.tablo_il, self.col_il_id, self.col_il_ad, self.type_il_ad,
            self.len_il_ad, self.null_il_ad,
            self.tablo_ilce, self.col_ilce_id, self.col_ilce_ad, self.type_ilce_ad,
            self.len_ilce_ad, self.null_ilce_ad, self.col_ilce_ilfk, self.null_ilce_ilfk,
            self.tablo_mah, self.col_mah_id, self.col_mah_ad, self.type_mah_ad,
            self.len_mah_ad, self.null_mah_ad, self.col_mah_ilfk, self.null_mah_ilfk,
            self.col_mah_cfk, self.null_mah_cfk,
        ]
        for v in watch:
            v.trace_add("write", lambda *_: self._refresh_schema())

        self._refresh_schema()

    def _tablo_block(self, parent, rows):
        r = 0
        for item in rows:
            if item is None:
                ttk.Separator(parent, orient="horizontal").grid(
                    row=r, column=0, columnspan=6, sticky="ew", pady=4, padx=4)
                r += 1
                continue

            label, col_var, type_var, len_var, null_var, show_len, show_null, ro_type = item

            if col_var is None:
                ttk.Label(parent, text=label, foreground="#1a5276",
                          font=("TkDefaultFont", 9, "bold")).grid(
                    row=r, column=0, columnspan=6, sticky="w", padx=6, pady=(6, 1))
                r += 1
                continue

            ttk.Label(parent, text=label).grid(row=r, column=0, sticky="w", padx=6, pady=3)
            ttk.Entry(parent, textvariable=col_var, width=18).grid(
                row=r, column=1, sticky="w", padx=3, pady=3)

            if type_var:
                state = "disabled" if ro_type else "readonly"
                cb = ttk.Combobox(parent, textvariable=type_var,
                                  values=ALL_TYPES, state=state, width=11)
                cb.grid(row=r, column=2, sticky="w", padx=3, pady=3)

            if show_len and len_var:
                ttk.Label(parent, text="Uzunluk:").grid(row=r, column=3, sticky="w", padx=(8, 1))
                ttk.Spinbox(parent, from_=1, to=4000, textvariable=len_var,
                            width=6).grid(row=r, column=4, sticky="w", padx=2)

            if show_null and null_var:
                ttk.Checkbutton(parent, text="NULL", variable=null_var).grid(
                    row=r, column=5, sticky="w", padx=4)

            r += 1

    def _refresh_schema(self, *_):
        def pk_def(type_var):
            return f"{type_var.get()}  [PK]"

        def str_def(type_var, len_var, null_var):
            t = type_var.get()
            try:
                l = len_var.get()
            except Exception:
                l = "?"
            n = "NULL" if null_var.get() else "NOT NULL"
            return f"{t}({l})  {n}"

        sep = "─" * 52

        def tbl(name, cols):
            lines = [f"  TABLE  {name}"]
            for cname, ctype in cols:
                lines.append(f"    {cname:<22} {ctype}")
            return "\n".join(lines)

        il_t = self.tablo_il.get() or "?"
        ilce_t = self.tablo_ilce.get() or "?"
        mah_t = self.tablo_mah.get() or "?"

        txt = sep + "\n"
        txt += tbl(il_t, [
            (self.col_il_id.get() or "?", pk_def(self.type_il_id)),
            (self.col_il_ad.get() or "?", str_def(self.type_il_ad, self.len_il_ad, self.null_il_ad)),
        ]) + "\n\n"

        txt += tbl(ilce_t, [
            (self.col_ilce_id.get() or "?", pk_def(self.type_ilce_id)),
            (self.col_ilce_ad.get() or "?", str_def(self.type_ilce_ad, self.len_ilce_ad, self.null_ilce_ad)),
            (self.col_ilce_ilfk.get() or "?",
             f"INT  {'NULL' if self.null_ilce_ilfk.get() else 'NOT NULL'}  "
             f"FK→{il_t}.{self.col_il_id.get() or '?'}"),
        ]) + "\n\n"

        txt += tbl(mah_t, [
            (self.col_mah_id.get() or "?", pk_def(self.type_mah_id)),
            (self.col_mah_ad.get() or "?", str_def(self.type_mah_ad, self.len_mah_ad, self.null_mah_ad)),
            (self.col_mah_ilfk.get() or "?",
             f"INT  {'NULL' if self.null_mah_ilfk.get() else 'NOT NULL'}  "
             f"FK→{il_t}.{self.col_il_id.get() or '?'}"),
            (self.col_mah_cfk.get() or "?",
             f"INT  {'NULL' if self.null_mah_cfk.get() else 'NOT NULL'}  "
             f"FK→{ilce_t}.{self.col_ilce_id.get() or '?'}"),
        ]) + "\n"
        txt += sep

        self.schema_lbl.config(text=txt)

    # ─ TAB 2 : Dosyalar & Okuma Ayarları ────────
    def _build_tab2(self):
        f = self.tab2
        pad = dict(padx=10, pady=6)

        # İl dosyası
        il_frm = ttk.LabelFrame(f, text="İl Dosyası")
        il_frm.grid(row=0, column=0, columnspan=4, sticky="ew", **pad)
        ttk.Entry(il_frm, textvariable=self.il_path, width=62).grid(
            row=0, column=0, padx=5, pady=4, columnspan=3)
        ttk.Button(il_frm, text="Seç…",
                   command=lambda: self._pick(self.il_path)).grid(row=0, column=3, padx=4)
        ttk.Label(il_frm, text="Başlangıç Satırı:").grid(row=1, column=0, sticky="w", padx=5)
        ttk.Spinbox(il_frm, from_=1, to=9999, textvariable=self.il_start, width=7).grid(
            row=1, column=1, sticky="w")
        ttk.Label(il_frm, text="Veri Sütunu (örn: C):").grid(row=1, column=2, sticky="w", padx=10)
        ttk.Entry(il_frm, textvariable=self.il_col, width=5).grid(row=1, column=3, sticky="w")

        # İlçe dosyası
        ilce_frm = ttk.LabelFrame(f, text="İlçe Dosyası")
        ilce_frm.grid(row=1, column=0, columnspan=4, sticky="ew", **pad)
        ttk.Entry(ilce_frm, textvariable=self.ilce_path, width=62).grid(
            row=0, column=0, padx=5, pady=4, columnspan=3)
        ttk.Button(ilce_frm, text="Seç…",
                   command=lambda: self._pick(self.ilce_path)).grid(row=0, column=3, padx=4)
        ttk.Label(ilce_frm, text="İlçe Sayısı Sütunu (örn: M):").grid(
            row=1, column=0, sticky="w", padx=5)
        ttk.Entry(ilce_frm, textvariable=self.ilce_exp_col, width=5).grid(
            row=1, column=1, sticky="w")

        # Mahalle dosyası
        mah_frm = ttk.LabelFrame(f, text="Mahalle Dosyası")
        mah_frm.grid(row=2, column=0, columnspan=4, sticky="ew", **pad)
        ttk.Entry(mah_frm, textvariable=self.mah_path, width=62).grid(
            row=0, column=0, padx=5, pady=4, columnspan=3)
        ttk.Button(mah_frm, text="Seç…",
                   command=lambda: self._pick(self.mah_path)).grid(row=0, column=3, padx=4)
        ttk.Label(mah_frm, text="Başlangıç Satırı:").grid(row=1, column=0, sticky="w", padx=5)
        ttk.Spinbox(mah_frm, from_=1, to=9999, textvariable=self.mah_start, width=7).grid(
            row=1, column=1, sticky="w")
        ttk.Label(mah_frm, text="Ad Sütunu:").grid(row=2, column=0, sticky="w", padx=5)
        ttk.Entry(mah_frm, textvariable=self.mah_d, width=5).grid(row=2, column=1, sticky="w")
        ttk.Label(mah_frm, text="Bağlantı Sütunu (İL→İLÇE→...):").grid(
            row=3, column=0, sticky="w", padx=5)
        ttk.Entry(mah_frm, textvariable=self.mah_f, width=5).grid(row=3, column=1, sticky="w")

        f.columnconfigure(0, weight=1)

    # ─ TAB 3 ───────────────────────────────────
    def _build_tab3(self):
        f = self.tab3

        top = ttk.Frame(f)
        top.pack(fill=tk.X, padx=8, pady=8)

        ttk.Button(top, text="▶  Verileri Oku & SQL Oluştur",
                   command=self._run_parse).pack(side=tk.LEFT, padx=6)

        self.lbl_il = ttk.Label(top, text="İl: —")
        self.lbl_ilce = ttk.Label(top, text="İlçe: —")
        self.lbl_mah = ttk.Label(top, text="Mahalle: —")
        for lbl in (self.lbl_il, self.lbl_ilce, self.lbl_mah):
            lbl.pack(side=tk.LEFT, padx=16)

        ttk.Button(top, text="💾  SQL'i Kaydet (.sql)",
                   command=self._save_sql).pack(side=tk.RIGHT, padx=8)

        self.sql_view = scrolledtext.ScrolledText(
            f, wrap=tk.NONE, font=("Courier New", 9))
        self.sql_view.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

    # ─ TAB 4 ───────────────────────────────────
    def _build_tab4(self):
        f = self.tab4
        pad = dict(padx=12, pady=6)

        conn_frm = ttk.LabelFrame(f, text="Veritabanı Bağlantısı")
        conn_frm.grid(row=0, column=0, columnspan=3, sticky="ew", **pad)
        ttk.Label(conn_frm, text="Bağlantı Dizesi / Dosya Yolu:").grid(
            row=0, column=0, sticky="w", padx=6, pady=4)
        ttk.Entry(conn_frm, textvariable=self.conn_str, width=68).grid(
            row=0, column=1, sticky="ew", padx=4)
        ttk.Button(conn_frm, text="SQLite Seç…",
                   command=self._pick_sqlite).grid(row=0, column=2, padx=6)

        hints = {
            "SQLite": "Dosya yolu yazın ya da Seç butonunu kullanın.   Örn: C:\\veritabani.db",
            "PostgreSQL": "Örn: host=localhost dbname=mydb user=postgres password=xxx",
            "MySQL": "Örn: host=localhost;port=3306;user=root;password=xxx;database=mydb",
            "MSSQL": "Örn: Server=94.x.x.x;Database=myDb;User Id=user;Password=pwd;",
        }
        self.hint_lbl = ttk.Label(conn_frm, text=hints["MSSQL"], foreground="gray")
        self.hint_lbl.grid(row=1, column=1, sticky="w", padx=4, pady=2)
        self.engine.trace_add("write",
                              lambda *_: self.hint_lbl.config(text=hints.get(self.engine.get(), "")))

        self.progress = ttk.Progressbar(f, length=700, mode="determinate")
        self.progress.grid(row=1, column=0, columnspan=3, padx=12, pady=14, sticky="ew")

        self.btn_push = ttk.Button(f, text="🚀  DB'ye Aktar", command=self._run_push)
        self.btn_push.grid(row=2, column=0, columnspan=3, pady=6)

        self.push_log = scrolledtext.ScrolledText(f, height=14, font=("Courier New", 9))
        self.push_log.grid(row=3, column=0, columnspan=3, padx=12, pady=6, sticky="nsew")

        f.columnconfigure(1, weight=1)
        f.rowconfigure(3, weight=1)

    # ── YARDIMCILAR ────────────────────────────
    def _pick(self, var):
        p = filedialog.askopenfilename(
            filetypes=[("Excel", "*.xlsx *.xls *.xlsm"), ("Tümü", "*.*")])
        if p:
            var.set(p)

    def _pick_sqlite(self):
        p = filedialog.asksaveasfilename(
            defaultextension=".db", filetypes=[("SQLite DB", "*.db"), ("Tümü", "*.*")])
        if p:
            self.conn_str.set(p)

    def _save_sql(self):
        if not self.sql_text:
            messagebox.showwarning("Uyarı", "Önce verileri okuyun (Tab 3).")
            return
        p = filedialog.asksaveasfilename(
            defaultextension=".sql", filetypes=[("SQL", "*.sql")])
        if p:
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(self.sql_text)
            messagebox.showinfo("Kaydedildi", f"SQL dosyası kaydedildi:\n{p}")

    def _safe_int(self, var, default=100):
        try:
            return var.get()
        except Exception:
            return default

    def _cfg(self):
        return {
            'il_tablo': self.tablo_il.get(),
            'il_id_col': self.col_il_id.get(),
            'il_ad_col': self.col_il_ad.get(),
            'il_ad_type': self.type_il_ad.get(),
            'il_ad_len': self._safe_int(self.len_il_ad, 100),
            'il_ad_null': self.null_il_ad.get(),
            'ilce_tablo': self.tablo_ilce.get(),
            'ilce_id_col': self.col_ilce_id.get(),
            'ilce_ad_col': self.col_ilce_ad.get(),
            'ilce_ad_type': self.type_ilce_ad.get(),
            'ilce_ad_len': self._safe_int(self.len_ilce_ad, 100),
            'ilce_ad_null': self.null_ilce_ad.get(),
            'ilce_il_fk': self.col_ilce_ilfk.get(),
            'ilce_ilfk_null': self.null_ilce_ilfk.get(),
            'mah_tablo': self.tablo_mah.get(),
            'mah_id_col': self.col_mah_id.get(),
            'mah_ad_col': self.col_mah_ad.get(),
            'mah_ad_type': self.type_mah_ad.get(),
            'mah_ad_len': self._safe_int(self.len_mah_ad, 500),
            'mah_ad_null': self.null_mah_ad.get(),
            'mah_il_fk': self.col_mah_ilfk.get(),
            'mah_ilfk_null': self.null_mah_ilfk.get(),
            'mah_ilce_fk': self.col_mah_cfk.get(),
            'mah_cfk_null': self.null_mah_cfk.get(),
        }

    # ── PARSE ──────────────────────────────────
    def _run_parse(self):
        try:
            self.iller = parse_il(
                self.il_path.get(), self.il_start.get(), self.il_col.get())
            self.ilceler = parse_ilce(
                self.ilce_path.get(), self.iller, self.ilce_exp_col.get())
            self.mahalleler, self.extra_ilceler = parse_mahalle(
                self.mah_path.get(), self.iller, self.ilceler,
                start_row=self.mah_start.get(),
                d_col=self.mah_d.get(), f_col=self.mah_f.get())

            self.sql_text = gen_sql(
                self.iller, self.ilceler, self.extra_ilceler, self.mahalleler,
                self._cfg(), self.engine.get())

            self.lbl_il.config(text=f"İl: {len(self.iller)}")
            extra_note = (f" (+{len(self.extra_ilceler)} il merkezi)"
                          if self.extra_ilceler else "")
            self.lbl_ilce.config(text=f"İlçe: {len(self.ilceler)}{extra_note}")
            self.lbl_mah.config(text=f"Mahalle: {len(self.mahalleler)}")
            self.sql_view.delete("1.0", tk.END)
            self.sql_view.insert(tk.END, self.sql_text)

            extra_msg = ""
            if self.extra_ilceler:
                isimler = "\n".join(
                    f"  • {e[1]}  (İl ID: {e[2]})" for e in self.extra_ilceler)
                extra_msg = (f"\n\n⚠️  {len(self.extra_ilceler)} adet eksik "
                             f"İl Merkezi ilçesi otomatik oluşturuldu:\n{isimler}")

            messagebox.showinfo("Başarılı",
                                f"Veriler okundu!\n"
                                f"  İl      : {len(self.iller)}\n"
                                f"  İlçe    : {len(self.ilceler)}\n"
                                f"  Mahalle : {len(self.mahalleler)}"
                                + extra_msg)
        except Exception as e:
            messagebox.showerror("Hata", str(e))

    # ── PUSH ───────────────────────────────────
    def _run_push(self):
        if not self.sql_text:
            messagebox.showwarning("Uyarı", "Önce Tab 3'ten verileri okuyun.")
            return
        conn = self.conn_str.get().strip()
        if not conn:
            messagebox.showwarning("Uyarı", "Bağlantı dizesi boş.")
            return

        self.btn_push.config(state=tk.DISABLED)
        self.progress["value"] = 0
        self.push_log.delete("1.0", tk.END)
        self.push_log.insert(tk.END, "Aktarım başlıyor…\n")

        def progress_cb(val):
            self.progress["value"] = val
            self.update_idletasks()

        def done_cb():
            self.push_log.insert(tk.END, "✅ Tüm veriler başarıyla aktarıldı!\n")
            self.progress["value"] = 100
            self.btn_push.config(state=tk.NORMAL)
            messagebox.showinfo("Tamamlandı", "Veriler veritabanına aktarıldı.")

        def error_cb(msg):
            self.push_log.insert(tk.END, f"❌ Hata: {msg}\n")
            self.btn_push.config(state=tk.NORMAL)
            messagebox.showerror("Hata", msg)

        threading.Thread(
            target=push_to_db,
            args=(self.sql_text, self.engine.get(), conn,
                  progress_cb, done_cb, error_cb),
            daemon=True
        ).start()
