
import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


# CLASS MAHASISWA
class Mahasiswa(BaseModel):
    nim: str = Field(min_length=1)
    nama: str = Field(min_length=1)
    jurusan: str = Field(min_length=1)
    semester: int = Field(gt=0)


# CLASS DATABASE
class DatabaseMahasiswa:

    def __init__(self):
        self.nama_database = "mahasiswa.db"
        self.buat_tabel()

    def koneksi(self):
        return sqlite3.connect(self.nama_database)

    def buat_tabel(self):
        conn = self.koneksi()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS mahasiswa (
                nim TEXT PRIMARY KEY,
                nama TEXT NOT NULL,
                jurusan TEXT NOT NULL,
                semester INTEGER NOT NULL
            )
        """)

        conn.commit()
        conn.close()

    # CREATE
    def tambah(self, data):
        conn = self.koneksi()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO mahasiswa
                VALUES (?, ?, ?, ?)
            """, (
                data.nim,
                data.nama,
                data.jurusan,
                data.semester
            ))

            conn.commit()

        except sqlite3.IntegrityError:
            raise HTTPException(
                status_code=400,
                detail="NIM sudah terdaftar"
            )

        finally:
            conn.close()

        return data

    # READ
    def tampilkan_semua(self):
        conn = self.koneksi()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM mahasiswa")
        hasil = cursor.fetchall()
        conn.close()

        return [
            {
                "nim": row[0],
                "nama": row[1],
                "jurusan": row[2],
                "semester": row[3]
            }
            for row in hasil
        ]

    def cari(self, nim):
        conn = self.koneksi()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM mahasiswa WHERE nim = ?",
            (nim,)
        )

        row = cursor.fetchone()
        conn.close()

        if row is None:
            raise HTTPException(
                status_code=404,
                detail="Data tidak ditemukan"
            )

        return {
            "nim": row[0],
            "nama": row[1],
            "jurusan": row[2],
            "semester": row[3]
        }

    # UPDATE
    def ubah(self, nim, data):
        conn = self.koneksi()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE mahasiswa
            SET nama = ?, jurusan = ?, semester = ?
            WHERE nim = ?
        """, (
            data.nama,
            data.jurusan,
            data.semester,
            nim
        ))

        berhasil = cursor.rowcount
        conn.commit()
        conn.close()

        if berhasil == 0:
            raise HTTPException(
                status_code=404,
                detail="Data tidak ditemukan"
            )

        return {
            "nim": nim,
            "nama": data.nama,
            "jurusan": data.jurusan,
            "semester": data.semester
        }

    # DELETE
    def hapus(self, nim):
        conn = self.koneksi()
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM mahasiswa WHERE nim = ?",
            (nim,)
        )

        berhasil = cursor.rowcount
        conn.commit()
        conn.close()

        if berhasil == 0:
            raise HTTPException(
                status_code=404,
                detail="Data tidak ditemukan"
            )

        return {
            "pesan": "Data berhasil dihapus"
        }


# OBJECT DATABASE
db = DatabaseMahasiswa()


# REST API
app = FastAPI(
    title="REST API Data Mahasiswa",
    description="Aplikasi CRUD Berbasis OOP",
    version="1.0"
)


@app.get("/")
def halaman_utama():
    return {
        "pesan": "Selamat datang di REST API Mahasiswa",
        "status": "API berjalan"
    }


# CREATE
@app.post("/mahasiswa", status_code=201)
def tambah_mahasiswa(data: Mahasiswa):
    hasil = db.tambah(data)

    return {
        "pesan": "Data berhasil ditambahkan",
        "data": hasil
    }


# READ SEMUA DATA
@app.get("/mahasiswa")
def tampilkan_mahasiswa():
    return {
        "data": db.tampilkan_semua()
    }


# READ BERDASARKAN NIM
@app.get("/mahasiswa/{nim}")
def cari_mahasiswa(nim: str):
    return {
        "data": db.cari(nim)
    }


# UPDATE
@app.put("/mahasiswa/{nim}")
def ubah_mahasiswa(nim: str, data: Mahasiswa):
    hasil = db.ubah(nim, data)

    return {
        "pesan": "Data berhasil diperbarui",
        "data": hasil
    }


# DELETE
@app.delete("/mahasiswa/{nim}")
def hapus_mahasiswa(nim: str):
    return db.hapus(nim)
