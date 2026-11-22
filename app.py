import pandas as pd
import streamlit as st

st.set_page_config(page_title="Tubes AKA - Naive String Matching", layout="wide")


@st.cache_data
def load_data():
  return pd.read_csv("archive/tourism_with_id.csv")


try:
  df = load_data()
except FileNotFoundError:
  df = None

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "1. Beranda",
    "2. Dataset",
    "3. Simulasi",
    "4. Benchmark & Grafik",
    "5. Kesimpulan",
])

with tab1:
  st.title("Analisis Kompleksitas Algoritma: Naive String Matching")
  st.write("Studi Kasus: Pencarian Frekuensi Kategori Pariwisata di Indonesia")

with tab2:
  st.header("Data Pariwisata Indonesia")
  if df is not None:
    st.success(f"Data berhasil dibaca! Total baris: {len(df)}")
    st.dataframe(
        df[["Place_Name", "City", "Category", "Description"]].head(10),
        use_container_width=True,
    )
  else:
    st.error("File archive/tourism_with_id.csv tidak ditemukan.")

with tab3:
  st.header("Simulasi Pencarian")
  st.write("Implementasi iteratif dan rekursif.")

with tab4:
  st.header("Benchmark & Grafik")
  st.write("Perbandingan waktu eksekusi.")

with tab5:
  st.header("Kesimpulan")
  st.write("Ringkasan analisis kompleksitas.")