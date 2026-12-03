"""Ubah data/raw/wilayah.sql menjadi database SQLite yang bisa dibuka di VS Code.

File SQL aslinya adalah dump MySQL dengan satu tabel `wilayah(kode, nama)`.
Supaya enak dilihat sebagai tabel, isinya dimasukkan ke SQLite dan ditambah
kolom turunan: tingkat wilayah, kode induk, dan jenis desa/kelurahan.

Hasil:
    data/processed/wilayah.sqlite
        tabel  : wilayah
        view   : desa_lengkap, ringkasan_provinsi

Cara pakai (dari folder root repo):
    python src/sql_to_sqlite.py

Setelah itu buka file .sqlite di VS Code dengan extension "SQLite Viewer".
"""

import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.convert_wilayah import read_sql  # noqa: E402

SQL_PATH = ROOT / "data" / "raw" / "wilayah.sql"
DB_PATH = ROOT / "data" / "processed" / "wilayah.sqlite"

TINGKAT = {1: "provinsi", 2: "kabupaten", 3: "kecamatan", 4: "desa"}
JENIS = {"1": "kelurahan", "2": "desa", "3": "desa_adat"}

SCHEMA = """
CREATE TABLE wilayah (
    kode    TEXT PRIMARY KEY,
    nama    TEXT NOT NULL,
    tingkat TEXT NOT NULL CHECK (tingkat IN ('provinsi', 'kabupaten', 'kecamatan', 'desa')),
    induk   TEXT REFERENCES wilayah(kode),
    jenis   TEXT
);

CREATE INDEX idx_wilayah_nama    ON wilayah (nama);
CREATE INDEX idx_wilayah_induk   ON wilayah (induk);
CREATE INDEX idx_wilayah_tingkat ON wilayah (tingkat);
"""

VIEWS = """
-- Satu baris per desa/kelurahan, lengkap dengan nama kecamatan/kabupaten/provinsi.
CREATE VIEW desa_lengkap AS
SELECT d.kode  AS kode_desa,
       d.nama  AS nama_desa,
       d.jenis AS jenis,
       kec.kode AS kode_kecamatan, kec.nama AS nama_kecamatan,
       kab.kode AS kode_kabupaten, kab.nama AS nama_kabupaten,
       prov.kode AS kode_provinsi, prov.nama AS nama_provinsi
FROM wilayah AS d
JOIN wilayah AS kec  ON kec.kode  = d.induk
JOIN wilayah AS kab  ON kab.kode  = kec.induk
JOIN wilayah AS prov ON prov.kode = kab.induk
WHERE d.tingkat = 'desa';

-- Jumlah desa/kelurahan per provinsi.
CREATE VIEW ringkasan_provinsi AS
SELECT prov.kode AS kode_provinsi,
       prov.nama AS provinsi,
       COUNT(*)                     AS jumlah_desa,
       SUM(d.jenis = 'desa')        AS desa,
       SUM(d.jenis = 'kelurahan')   AS kelurahan,
       SUM(d.jenis = 'desa_adat')   AS desa_adat
FROM wilayah AS d
JOIN wilayah AS kec  ON kec.kode  = d.induk
JOIN wilayah AS kab  ON kab.kode  = kec.induk
JOIN wilayah AS prov ON prov.kode = kab.induk
WHERE d.tingkat = 'desa'
GROUP BY prov.kode, prov.nama;
"""


def baris_wilayah(names):
    for kode, nama in names.items():
        bagian = kode.split(".")
        tingkat = TINGKAT.get(len(bagian))
        if tingkat is None:
            continue
        induk = ".".join(bagian[:-1]) or None
        jenis = JENIS.get(bagian[-1][0]) if tingkat == "desa" else None
        yield kode, nama, tingkat, induk, jenis


def main():
    names = read_sql(SQL_PATH)
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()

    con = sqlite3.connect(DB_PATH)
    try:
        con.executescript(SCHEMA)
        con.executemany(
            "INSERT INTO wilayah (kode, nama, tingkat, induk, jenis) VALUES (?, ?, ?, ?, ?)",
            baris_wilayah(names),
        )
        con.executescript(VIEWS)
        con.commit()

        print(f"Database : {DB_PATH.relative_to(ROOT)}")
        for tingkat in ("provinsi", "kabupaten", "kecamatan", "desa"):
            jumlah = con.execute(
                "SELECT COUNT(*) FROM wilayah WHERE tingkat = ?", (tingkat,)
            ).fetchone()[0]
            print(f"{tingkat.capitalize():14}: {jumlah:,}".replace(",", "."))
        print("View     : desa_lengkap, ringkasan_provinsi")
    finally:
        con.close()


if __name__ == "__main__":
    main()
