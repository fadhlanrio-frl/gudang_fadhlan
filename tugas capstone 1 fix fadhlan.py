# Aplikasi Gudang Furniture & Material Fadhlan

import mysql.connector
import sys
import pymysql
from pymysql.cursors import DictCursor
import matplotlib.pyplot as plt
from tabulate import tabulate


# CONNECT KE DATABASE

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Abcdefghardy123",
    database="gudang_fadhlan"
)
cursor = db.cursor(dictionary=True)


# FUNGSI UTAMA DATABASE

def create_tables():
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS barang (
            kode VARCHAR(10) PRIMARY KEY,
            nama VARCHAR(100),
            kategori VARCHAR(50),
            stok INT,
            harga INT
        )
    """)
    db.commit()


# FORMAT PRINT TABLE

def format_and_print(rows):
    if not rows:
        print("Data kosong.")
        return
    table = []
    for r in rows:
        table.append([
            r['kode'],
            r['nama'],
            r['stok'],
            f"Rp {r['harga']}",
            r['kategori']
        ])
    print(tabulate(table, headers=["kode","Nama","Stok","Harga","Kategori"], tablefmt="fancy_grid"))


# 1. TAMBAH BARANG

def tambah_barang():
    kategori = input("Masukkan kategori (material/furniture): ").lower()
    kode = input("Masukkan kode barang: ").upper()
    nama = input("Masukkan nama barang: ")
    stok = int(input("Masukkan stok: "))
    harga = int(input("Masukkan harga: "))

    cursor.execute("SELECT kode FROM barang WHERE kode=%s", (kode,))
    if cursor.fetchone():
        print("kode barang sudah ada.")
        return

    cursor.execute(
        "INSERT INTO barang (kode, nama, kategori, stok, harga) VALUES (%s, %s, %s, %s, %s)",
        (kode, nama, kategori, stok, harga)
    )
    db.commit()
    print("Barang berhasil ditambahkan!")


# 2. TAMPILKAN DATA

def tampilkan_data():
    print("1. Material\n2. Furniture\n3. Semua")
    p = input("Pilih: ")
    if p == "1":
        cursor.execute("SELECT * FROM barang WHERE kategori='material'")
    elif p == "2":
        cursor.execute("SELECT * FROM barang WHERE kategori='furniture'")
    else:
        cursor.execute("SELECT * FROM barang")
    rows = cursor.fetchall()
    format_and_print(rows)


# 3. UPDATE BARANG

def update_barang():
    kode = input("Masukkan kode barang: ").upper()
    cursor.execute("SELECT * FROM barang WHERE kode=%s", (kode,))
    data = cursor.fetchone()
    if not data:
        print("Barang tidak ditemukan.")
        return

    print("Barang ditemukan:")
    format_and_print([data])

    nama = input("Nama baru (enter skip): ") or data['nama']
    stok = input("Stok baru (enter skip): ") or data['stok']
    harga = input("Harga baru (enter skip): ") or data['harga']

    cursor.execute(
        "UPDATE barang SET nama=%s, stok=%s, harga=%s WHERE kode=%s",
        (nama, stok, harga, kode)
    )
    db.commit()
    print("Barang berhasil diupdate.")


# 4. HAPUS BARANG

def hapus_barang():
    kode = input("Masukkan kode barang yang ingin dihapus: ").upper()
    cursor.execute("SELECT * FROM barang WHERE kode=%s", (kode,))
    if not cursor.fetchone():
        print("Barang tidak ditemukan.")
        return
    cursor.execute("DELETE FROM barang WHERE kode=%s", (kode,))
    db.commit()
    print("Barang berhasil dihapus.")


# 5. CARI BARANG

def cari_barang():
    keyword = input("Masukkan nama/kode barang: ")
    cursor.execute("SELECT * FROM barang WHERE nama LIKE %s OR kode LIKE %s", (f"%{keyword}%", f"%{keyword}%"))
    rows = cursor.fetchall()
    format_and_print(rows)


# 6. STATISTIK (MEAN)

def statistik():
    kolom = input("Hitung rata-rata kolom apa? (stok/harga): ")
    cursor.execute(f"SELECT AVG({kolom}) AS mean FROM barang")
    result = cursor.fetchone()
    print(f"Rata-rata {kolom}: {result['mean']}")


# Visualisasi (menu internal loop)

def visualisasi(conn):
    while True:
        print("\n=== MENU VISUALISASI DATA ===")
        print("1. Pie Chart (Distribusi kategori)")
        print("2. Bar Chart (Stok tiap barang)")
        print("3. Histogram (Distribusi harga)")
        print("4. Lihat tabel kategori (text)")
        print("5. Kembali ke menu utama")
        pilihan = input("Pilih (1-5): ").strip()

        if pilihan == "1":
            with conn.cursor(dictionary=True) as cur:
                cur.execute("SELECT kategori, COUNT(*) as jumlah FROM barang GROUP BY kategori")
                rows = cur.fetchall()
            if not rows:
                print("Tidak ada data kategori.")
                continue
            kategori = [r['kategori'] for r in rows]
            jumlah = [r['jumlah'] for r in rows]
            plt.figure()
            plt.pie(jumlah, labels=kategori, autopct='%1.1f%%', startangle=90)
            plt.title("Distribusi Barang per Kategori")
            plt.axis('equal')
            plt.show()

        elif pilihan == "2":
            with conn.cursor(dictionary=True) as cur:
                cur.execute("SELECT nama, stok FROM barang ORDER BY stok DESC")
                rows = cur.fetchall()
            if not rows:
                print("Tidak ada data stok.")
                continue
            nama = [r['nama'] for r in rows]
            stok = [r['stok'] for r in rows]
            plt.figure(figsize=(10,5))
            plt.bar(nama, stok)
            plt.title("Stok Barang")
            plt.xlabel("Nama Barang")
            plt.ylabel("Stok")
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            plt.show()

        elif pilihan == "3":
            with conn.cursor(dictionary=True) as cur:
                cur.execute("SELECT harga FROM barang WHERE harga IS NOT NULL")
                rows = cur.fetchall()
            if not rows:
                print("Tidak ada data harga.")
                continue
            harga = [float(r['harga']) for r in rows]
            plt.figure()
            plt.hist(harga, bins=10)
            plt.title("Distribusi Harga Barang")
            plt.xlabel("Harga")
            plt.ylabel("Frekuensi")
            plt.tight_layout()
            plt.show()

        elif pilihan == "4":
            with conn.cursor(dictionary=True) as cur:
                cur.execute("SELECT kategori, COUNT(*) as jumlah FROM barang GROUP BY kategori")
                rows = cur.fetchall()
            print("\nKategori\tJumlah")
            print("-"*30)
            for r in rows:
                print(f"{r['kategori']}\t{r['jumlah']}")

        elif pilihan == "5":
            break
        else:
            print("Pilihan tidak valid. Coba lagi.")


# Menu utama

def main():
    conn = db
    print("=== Aplikasi Gudang Fadhlan ===")
    try:
        while True:
            print("\nMenu:")
            print("1. Tambah barang")
            print("2. Tampilkan data")
            print("3. Update barang")
            print("4. Hapus barang")
            print("5. Cari barang")
            print("6. Statistik")
            print("7. Visualisasi")
            print("8. Keluar")

            pilih = input("Pilih menu (1-7): ").strip()
            if pilih == "1":
                tambah_barang()
            elif pilih == "2":
                tampilkan_data()
            elif pilih == "3":
                update_barang()
            elif pilih == "4":
                hapus_barang()
            elif pilih == "5":
                cari_barang()
            elif pilih == "6":
                statistik()
            elif pilih == "7":
                visualisasi(conn)
            elif pilih == "8":
                print("Keluar. Sampai jumpa!")
                break
            else:
                print("Pilihan tidak valid. Masukkan angka 1-7.")
    except KeyboardInterrupt:
        print("\nDihentikan oleh pengguna.")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
