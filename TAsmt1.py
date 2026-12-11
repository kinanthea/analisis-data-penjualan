import io
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Analisis Data Penjualan", layout="wide")
st.title("Analisis Data Penjualan")
st.write(
    "Silakan unggah file **CSV** atau **Excel (.xlsx / .xls)** kamu terlebih dahulu, "
    "lalu pilih jenis analisis yang ingin ditampilkan."
)

uploaded_file = st.file_uploader(
    "Upload file dataset",
    type=["csv", "xlsx", "xls"],
)

if uploaded_file is None:
    st.info("Belum ada dataset yang diunggah. Silakan pilih file untuk mulai.")
    st.stop()

nama_file = uploaded_file.name.lower()
try:
    if nama_file.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    elif nama_file.endswith((".xlsx", ".xls")):
        df = pd.read_excel(uploaded_file)
    else:
        st.error("Format file tidak didukung. Gunakan file CSV, XLSX, atau XLS.")
        st.stop()
except Exception as e:
    st.error(f"Gagal membaca file: {e}")
    st.stop()

cols = list(df.columns)
if not cols:
    st.error("File kosong atau tidak memiliki kolom.")
    st.stop()


def tebak_kolom(daftar_kolom, kandidat):
    for k in kandidat:
        if k in daftar_kolom:
            return daftar_kolom.index(k)
    for idx, col in enumerate(daftar_kolom):
        low = str(col).strip().lower()
        if any(sub in low for sub in kandidat):
            return idx
    return 0


def format_angka(nilai):
    if pd.isna(nilai):
        return "-"
    val = float(nilai)
    if val.is_integer():
        return f"{int(val):,}"
    return f"{val:,.2f}"


st.success(
    f"Dataset **{uploaded_file.name}** berhasil dimuat "
    f"({df.shape[0]} baris, {df.shape[1]} kolom)."
)

with st.expander("Sesuaikan nama kolom dataset", expanded=True):
    c1, c2, c3 = st.columns(3)
    kol_produk = c1.selectbox(
        "Kolom Produk / Item",
        cols,
        index=tebak_kolom(cols, ["product", "produk", "item", "barang", "nama"]),
    )
    kol_qty = c2.selectbox(
        "Kolom Jumlah Terjual (Quantity)",
        cols,
        index=tebak_kolom(cols, ["quantity", "qty", "jumlah", "unit", "terjual"]),
    )
    kol_sales = c3.selectbox(
        "Kolom Total Penjualan (Total Sales)",
        cols,
        index=tebak_kolom(
            cols, ["total sales", "sales", "total", "penjualan", "revenue", "amount"]
        ),
    )

df_kerja = df.copy()
df_kerja[kol_qty] = pd.to_numeric(df_kerja[kol_qty], errors="coerce")
df_kerja[kol_sales] = pd.to_numeric(df_kerja[kol_sales], errors="coerce")

st.divider()

pilihan_analisis = st.selectbox(
    "Pilih analisis yang ingin ditampilkan:",
    [
        "-- Pilih salah satu analisis --",
        "Pratinjau & Info Dataset (head & info)",
        "Ringkasan Penjualan (Total, Barang Terjual, Rata-rata)",
        "Produk Terbanyak & Paling Sedikit Terjual (Quantity)",
        "Produk dengan Total Penjualan Terbesar (Total Sales)",
    ],
)

if pilihan_analisis == "-- Pilih salah satu analisis --":
    st.caption("Pilih jenis analisis di atas untuk melihat hasilnya.")

elif pilihan_analisis == "Pratinjau & Info Dataset (head & info)":
    tampilkan_semua = st.checkbox("Tampilkan semua data", value=False)

    if tampilkan_semua:
        st.subheader(f"Semua Data ({len(df_kerja)} baris)")
        st.dataframe(df_kerja, use_container_width=True)
    else:
        st.subheader("Pratinjau Data (5 baris teratas)")
        st.dataframe(df_kerja.head(), use_container_width=True)

    st.subheader("Info Dataset")
    buffer = io.StringIO()
    df_kerja.info(buf=buffer)
    st.text(buffer.getvalue())

elif pilihan_analisis == "Ringkasan Penjualan (Total, Barang Terjual, Rata-rata)":
    st.subheader("Ringkasan Penjualan")

    def ringkasan_penjualan(data):
        total_penjualan = data[kol_sales].sum()
        total_barang = data[kol_qty].sum()
        jumlah_transaksi = len(data)
        rata_rata = total_penjualan / jumlah_transaksi if jumlah_transaksi > 0 else 0
        return total_penjualan, total_barang, rata_rata

    total, barang, rata = ringkasan_penjualan(df_kerja)

    st.write("Total Penjualan:", format_angka(total))
    st.write("Jumlah Barang Terjual:", format_angka(barang))
    st.write("Rata-rata Penjualan:", format_angka(rata))

elif pilihan_analisis == "Produk Terbanyak & Paling Sedikit Terjual (Quantity)":
    st.subheader("Produk Berdasarkan Quantity")
    jumlah_produk = df_kerja.groupby(kol_produk)[kol_qty].sum().dropna()

    if jumlah_produk.empty:
        st.warning("Data kuantitas produk kosong atau tidak valid.")
    else:
        produk_terlaris = jumlah_produk.idxmax()
        produk_paling_sedikit = jumlah_produk.idxmin()

        st.write("Produk paling banyak terjual:", produk_terlaris)
        st.write("Jumlah terjual:", format_angka(jumlah_produk.max()))

        st.write("Produk paling sedikit terjual:", produk_paling_sedikit)
        st.write("Jumlah terjual:", format_angka(jumlah_produk.min()))

elif pilihan_analisis == "Produk dengan Total Penjualan Terbesar (Total Sales)":
    st.subheader("Produk dengan Total Penjualan Terbesar")
    penjualan_produk = df_kerja.groupby(kol_produk)[kol_sales].sum().dropna()

    if penjualan_produk.empty:
        st.warning("Data penjualan produk kosong atau tidak valid.")
    else:
        produk_penjualan_terbesar = penjualan_produk.idxmax()
        st.write("Produk dengan total penjualan terbesar:", produk_penjualan_terbesar)
        st.write("Total penjualan:", format_angka(penjualan_produk.max()))