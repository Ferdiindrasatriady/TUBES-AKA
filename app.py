import html
import time
import pandas as pd
import streamlit as st

from algorithms.iterative import naive_string_matching_iterative_detailed
from algorithms.recursive import naive_string_matching_recursive_detailed
from algorithms.visualization import generate_matching_steps


# ==========================================
# KONFIGURASI APLIKASI
# ==========================================

st.set_page_config(
    page_title="Tubes AKA - Naive String Matching",
    page_icon="🔎",
    layout="wide"
)


# ==========================================
# LOAD DATASET
# ==========================================

@st.cache_data
def load_data():
    return pd.read_csv("archive/tourism_with_id.csv")


try:
    df = load_data()
except FileNotFoundError:
    df = None


# ==========================================
# SESSION STATE
# ==========================================

if "search_result" not in st.session_state:
    st.session_state.search_result = None

if "visual_step" not in st.session_state:
    st.session_state.visual_step = 0

if "simulation_id" not in st.session_state:
    st.session_state.simulation_id = None


# ==========================================
# HELPER: HIGHLIGHT TEKS
# ==========================================

def create_highlight(text, positions, pattern_length):
    intervals = sorted(
        (position, position + pattern_length)
        for position in positions
    )

    merged = []

    for start, end in intervals:
        if merged and start <= merged[-1][1]:
            merged[-1] = (
                merged[-1][0],
                max(merged[-1][1], end)
            )
        else:
            merged.append((start, end))

    output = ""
    cursor = 0

    for start, end in merged:
        output += html.escape(text[cursor:start])

        output += (
            '<span style="background-color:#ffe066;'
            'color:#222;font-weight:bold;padding:2px 3px;'
            'border-radius:3px;">'
            + html.escape(text[start:end])
            + '</span>'
        )

        cursor = end

    output += html.escape(text[cursor:])

    return output


# ==========================================
# HELPER: VISUALISASI LANGKAH
# ==========================================

def render_visual_step(description, keyword, current, step_number, total_steps):

    text_value = str(description).lower()
    pattern_value = str(keyword).lower()

    start = current["position"]
    end = start + len(pattern_value)

    text_html = html.escape(text_value[:start])

    for index in range(start, min(end, len(text_value))):

        char = html.escape(text_value[index])

        if index == current["text_index"]:
            color = (
                "#16a34a"
                if current["matched"]
                else "#dc2626"
            )
        else:
            color = "#64748b"

        text_html += (
            f'<span style="background-color:{color};'
            f'color:white;padding:4px 6px;'
            f'border-radius:4px;">{char}</span>'
        )

    text_html += html.escape(text_value[end:])

    pattern_html = (
        "&nbsp;" * start
        + html.escape(pattern_value[:current["pattern_index"]])
        + (
            '<span style="background-color:'
            + (
                "#16a34a"
                if current["matched"]
                else "#dc2626"
            )
            + ';color:white;padding:4px 6px;'
            'border-radius:4px;">'
            + html.escape(current["pattern_char"])
            + '</span>'
        )
        + html.escape(
            pattern_value[current["pattern_index"] + 1:]
        )
    )

    st.markdown("**Teks:**")

    st.markdown(
        f'<div style="font-family:monospace;'
        f'font-size:17px;line-height:2.5;'
        f'white-space:pre-wrap;overflow-wrap:anywhere;">'
        f'{text_html}</div>',
        unsafe_allow_html=True
    )

    st.markdown("**Pola:**")

    st.markdown(
        f'<div style="font-family:monospace;'
        f'font-size:17px;line-height:2.5;'
        f'white-space:pre-wrap;overflow-wrap:anywhere;">'
        f'{pattern_html}</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Hijau = karakter cocok | "
        "Merah = karakter tidak cocok | "
        "Abu-abu = karakter lain dalam pola."
    )


# ==========================================
# HELPER: DATA GRAFIK DARI INPUT SIMULASI
# ==========================================

def build_simulation_chart_df(search_mode, data_to_search, pattern):
    total_items = len(data_to_search)

    if total_items == 0:
        return pd.DataFrame(), ""

    if search_mode == "Satu Destinasi":
        _, text = data_to_search[0]
        text_len = max(1, len(text))

        checkpoints = sorted(set([
            max(1, text_len // 4),
            max(1, text_len // 2),
            max(1, (3 * text_len) // 4),
            text_len
        ]))

        index_label = "Panjang Teks (karakter)"
        chart_rows = []

        for size in checkpoints:
            sub_text = text[:size]

            t0 = time.perf_counter()
            res_iter = naive_string_matching_iterative_detailed(sub_text, pattern)
            iter_time = time.perf_counter() - t0

            t0 = time.perf_counter()
            res_rec = naive_string_matching_recursive_detailed(sub_text, pattern)
            rec_time = time.perf_counter() - t0

            chart_rows.append({
                index_label: size,
                "Total Karakter": len(sub_text),
                "Iteratif (detik)": round(iter_time, 6),
                "Rekursif (detik)": round(rec_time, 6),
                "Perbandingan Iteratif": res_iter["comparisons"],
                "Perbandingan Rekursif": res_rec["comparisons"]
            })

        return pd.DataFrame(chart_rows).set_index(index_label), index_label

    raw_steps = [10, 25, 50, 100, 250, 500, 1000]
    checkpoints = sorted(set(
        [c for c in raw_steps if c < total_items] + [total_items]
    ))

    index_label = "Jumlah Destinasi (n)"
    chart_rows = []

    for n in checkpoints:
        subset_texts = [text for _, text in data_to_search[:n]]
        total_chars = sum(len(t) for t in subset_texts)

        t0 = time.perf_counter()
        iter_comp = 0
        for text in subset_texts:
            iter_comp += naive_string_matching_iterative_detailed(
                text, pattern
            )["comparisons"]
        iter_time = time.perf_counter() - t0

        t0 = time.perf_counter()
        rec_comp = 0
        for text in subset_texts:
            rec_comp += naive_string_matching_recursive_detailed(
                text, pattern
            )["comparisons"]
        rec_time = time.perf_counter() - t0

        chart_rows.append({
            index_label: n,
            "Total Karakter": total_chars,
            "Iteratif (detik)": round(iter_time, 6),
            "Rekursif (detik)": round(rec_time, 6),
            "Perbandingan Iteratif": iter_comp,
            "Perbandingan Rekursif": rec_comp
        })

    return pd.DataFrame(chart_rows).set_index(index_label), index_label


# ==========================================
# NAVIGASI TAB
# ==========================================

tab1, tab2, tab3, tab4 = st.tabs([
    "1. Beranda",
    "2. Dataset",
    "3. Simulasi",
    "4. Kesimpulan"
])


# ==========================================
# TAB 1 - BERANDA
# ==========================================

with tab1:

    st.title("Analisis Kompleksitas Algoritma")
    st.title("Naive String Matching")

    st.write(
        "Studi Kasus: Pencarian Frekuensi Kategori "
        "Pariwisata di Indonesia"
    )

    st.markdown("""
    Aplikasi ini membandingkan algoritma Naive String Matching
    versi iteratif dan rekursif untuk mencari kemunculan kata
    pada deskripsi destinasi wisata Indonesia.
    """)

    if df is not None:

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Destinasi", len(df))

        col2.metric(
            "Total Kategori",
            df["Category"].nunique()
        )

        col3.metric(
            "Total Kota",
            df["City"].nunique()
        )

        st.success("Dataset berhasil dimuat.")

    else:
        st.error("Dataset tidak ditemukan.")


# ==========================================
# TAB 2 - DATASET
# ==========================================

with tab2:

    st.header("Data Pariwisata Indonesia")

    if df is not None:

        st.success(
            f"Dataset berhasil dibaca! Total baris: {len(df)}"
        )

        st.write("### Filter Data")

        col1, col2 = st.columns(2)

        with col1:

            cities = ["Semua"] + sorted(
                df["City"].dropna().unique().tolist()
            )

            selected_city = st.selectbox(
                "Pilih Kota:",
                cities
            )

        with col2:

            categories = ["Semua"] + sorted(
                df["Category"].dropna().unique().tolist()
            )

            selected_category = st.selectbox(
                "Pilih Kategori:",
                categories
            )

        filtered_df = df.copy()

        if selected_city != "Semua":
            filtered_df = filtered_df[
                filtered_df["City"] == selected_city
            ]

        if selected_category != "Semua":
            filtered_df = filtered_df[
                filtered_df["Category"] == selected_category
            ]

        st.dataframe(
            filtered_df[
                ["Place_Name", "City", "Category", "Description"]
            ],
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"Menampilkan {len(filtered_df)} dari {len(df)} destinasi."
        )

    else:
        st.error("File dataset tidak ditemukan.")


# ==========================================
# TAB 3 - SIMULASI
# ==========================================

with tab3:

    st.header("Simulasi Naive String Matching")

    st.write(
        "Mencari frekuensi kemunculan kata pada deskripsi "
        "destinasi wisata Indonesia."
    )

    if df is None:

        st.error("Dataset tidak tersedia.")

    elif "Description" not in df.columns:

        st.error("Kolom Description tidak ditemukan.")

    else:

        tourism_data = df[
            df["Description"].notna()
        ].copy()

        st.subheader("1. Pilih Mode dan Ukuran Input")

        search_mode = st.radio(
            "Mode pencarian:",
            ["Satu Destinasi", "Seluruh Dataset"],
            horizontal=True,
            key="search_mode"
        )

        selected_row = None
        description = ""
        selected_index = None
        input_size = len(tourism_data)

        if search_mode == "Satu Destinasi":

            selected_index = st.selectbox(
                "Pilih destinasi wisata:",
                options=tourism_data.index,
                format_func=lambda x: str(
                    tourism_data.loc[x, "Place_Name"]
                ),
                key="selected_destination"
            )

            selected_row = tourism_data.loc[selected_index]

            description = str(
                selected_row["Description"]
            )

            input_size = 1

            st.write(
                f"**Destinasi:** {selected_row['Place_Name']} "
                f"({len(description):,} karakter)"
            )

            st.text_area(
                "Deskripsi destinasi:",
                value=description,
                height=130,
                disabled=True
            )

        else:

            max_rows = len(tourism_data)
            min_rows = 1 if max_rows >= 1 else 0

            input_size = st.slider(
                "Tentukan ukuran input (jumlah destinasi, n):",
                min_value=min_rows,
                max_value=max_rows,
                value=max_rows,
                step=1,
                key="dataset_input_size"
            )

            st.info(
                f"Ukuran input terpilih: {input_size:,} dari "
                f"{max_rows:,} deskripsi destinasi."
            )

        st.divider()

        st.subheader("2. Masukkan Kata Kunci")

        keyword = st.text_input(
            "Kata yang ingin dicari:",
            placeholder="Contoh: pantai",
            key="search_keyword"
        )

        algorithm = st.radio(
            "Pilih algoritma:",
            ["Iteratif", "Rekursif"],
            horizontal=True,
            key="selected_algorithm"
        )

        # ----------------------------------
        # MENJALANKAN PENCARIAN
        # ----------------------------------

        if st.button(
            "Mulai Pencarian",
            type="primary"
        ):

            if not keyword.strip():

                st.warning(
                    "Masukkan kata kunci terlebih dahulu."
                )

            else:

                search_keyword = keyword.strip()

                if algorithm == "Iteratif":

                    search_function = (
                        naive_string_matching_iterative_detailed
                    )

                else:

                    search_function = (
                        naive_string_matching_recursive_detailed
                    )

                results = []

                total_matches = 0
                total_comparisons = 0
                total_shifts = 0
                total_characters = 0

                if search_mode == "Satu Destinasi":

                    data_to_search = [
                        (selected_row, description)
                    ]

                else:

                    subset_df = tourism_data.iloc[:input_size]
                    data_to_search = [
                        (row, str(row["Description"]))
                        for _, row in subset_df.iterrows()
                    ]

                start_time = time.perf_counter()

                for row, text in data_to_search:

                    result = search_function(
                        text,
                        search_keyword
                    )

                    positions = result["positions"]

                    frequency = len(positions)

                    total_matches += frequency

                    total_comparisons += (
                        result["comparisons"]
                    )

                    total_shifts += result["shifts"]

                    total_characters += len(text)

                    if frequency > 0:

                        results.append({
                            "Destinasi": row["Place_Name"],
                            "Kota": row["City"],
                            "Kategori": row["Category"],
                            "Frekuensi": frequency,
                            "Posisi": positions
                        })

                elapsed_time = (
                    time.perf_counter() - start_time
                )

                chart_df, chart_index_label = build_simulation_chart_df(
                    search_mode,
                    data_to_search,
                    search_keyword
                )

                st.session_state.search_result = {
                    "mode": search_mode,
                    "input_size": input_size,
                    "keyword": search_keyword,
                    "algorithm": algorithm,
                    "description": description,
                    "selected_index": selected_index,
                    "results": results,
                    "total_matches": total_matches,
                    "total_comparisons": total_comparisons,
                    "total_shifts": total_shifts,
                    "total_characters": total_characters,
                    "elapsed_time": elapsed_time,
                    "chart_df": chart_df,
                    "chart_index_label": chart_index_label
                }

                st.session_state.visual_step = 0

                st.session_state.simulation_id = (
                    f"{selected_index}_{input_size}_{search_keyword.lower()}"
                )

                st.rerun()

        # ----------------------------------
        # MENAMPILKAN HASIL PENCARIAN
        # ----------------------------------

        search_result = st.session_state.search_result

        if search_result is not None:

            same_search = (
                search_result["mode"] == search_mode
                and search_result["input_size"] == input_size
                and search_result["keyword"] == keyword.strip()
                and search_result["algorithm"] == algorithm
                and (
                    search_mode == "Seluruh Dataset"
                    or search_result["selected_index"] == selected_index
                )
            )

            if same_search:

                st.divider()

                st.subheader("3. Hasil Pencarian")

                results = search_result["results"]

                total_matches = search_result["total_matches"]

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Total Kemunculan",
                    f"{total_matches:,}"
                )

                col2.metric(
                    "Destinasi Ditemukan",
                    len(results)
                )

                col3.metric(
                    "Algoritma",
                    search_result["algorithm"]
                )

                col4, col5, col6 = st.columns(3)

                col4.metric(
                    "Perbandingan Karakter",
                    f"{search_result['total_comparisons']:,}"
                )

                col5.metric(
                    "Posisi Pencarian Diperiksa",
                    f"{search_result['total_shifts']:,}"
                )

                col6.metric(
                    "Waktu Eksekusi",
                    f"{search_result['elapsed_time']:.6f} detik"
                )

                st.write(
                    f"**Ukuran input diuji:** "
                    f"{search_result['input_size']:,} destinasi"
                )

                st.write(
                    f"**Total panjang teks yang diperiksa:** "
                    f"{search_result['total_characters']:,} karakter"
                )

                st.write(
                    f"**Panjang pola pencarian:** "
                    f"{len(search_result['keyword'])} karakter"
                )

                st.write(
                    "**Kompleksitas kasus terburuk:** "
                    "O(n × m) untuk satu teks"
                )

                if results:

                    st.success(
                        f"Kata '{search_result['keyword']}' ditemukan "
                        f"sebanyak {total_matches:,} kali pada "
                        f"{len(results)} destinasi."
                    )

                    st.subheader("4. Tabel Hasil Pencarian")

                    result_df = pd.DataFrame(results)

                    st.dataframe(
                        result_df,
                        use_container_width=True,
                        hide_index=True
                    )

                    if search_mode == "Satu Destinasi":

                        st.subheader(
                            "5. Deskripsi dengan Highlight"
                        )

                        positions = results[0]["Posisi"]

                        highlighted = create_highlight(
                            description,
                            positions,
                            len(search_result["keyword"])
                        )

                        st.markdown(
                            f'<div style="padding:15px;'
                            f'background-color:#eeeeee;color:#222;'
                            f'border-radius:8px;line-height:1.8;">'
                            f'{highlighted}</div>',
                            unsafe_allow_html=True
                        )

                else:

                    st.warning(
                        "Kata kunci tidak ditemukan dalam data."
                    )

                # ----------------------------------
                # GRAFIK DARI INPUTAN SIMULASI
                # ----------------------------------

                chart_df = search_result.get("chart_df")

                if chart_df is not None and not chart_df.empty:

                    st.divider()

                    st.subheader("Grafik Perbandingan Running Time")

                    st.line_chart(
                        chart_df[[
                            "Iteratif (detik)",
                            "Rekursif (detik)"
                        ]]
                    )

                    st.subheader("Tabel Hasil Benchmark")

                    st.dataframe(
                        chart_df.reset_index(),
                        use_container_width=True,
                        hide_index=True
                    )

                    st.caption(
                        "Kompleksitas waktu kasus terburuk Naive String Matching "
                        "adalah O(n × m)."
                    )

        # ==================================
        # VISUALISASI KARAKTER INTERAKTIF
        # ==================================

        st.divider()

        st.subheader(
            "6. Visualisasi Proses Pencocokan Karakter"
        )

        st.write(
            "Gunakan tombol navigasi untuk melihat "
            "proses pencocokan karakter satu per satu."
        )

        search_result = st.session_state.search_result

        if (
            search_result is not None
            and search_result["mode"] == "Satu Destinasi"
            and search_result["keyword"] == keyword.strip()
            and search_result["selected_index"] == selected_index
        ):

            trace_steps = generate_matching_steps(
                search_result["description"],
                search_result["keyword"]
            )

            if trace_steps:

                total_steps = len(trace_steps)

                simulation_id = (
                    f"{selected_index}_{input_size}_"
                    f"{search_result['keyword'].lower()}"
                )

                if st.session_state.simulation_id != simulation_id:

                    st.session_state.simulation_id = simulation_id
                    st.session_state.visual_step = 0

                st.session_state.visual_step = max(
                    0,
                    min(
                        st.session_state.visual_step,
                        total_steps - 1
                    )
                )

                st.info(
                    f"Total langkah perbandingan: "
                    f"{total_steps:,}"
                )

                col_prev, col_next = st.columns(2)

                with col_prev:

                    if st.button(
                        "⬅ Sebelumnya",
                        disabled=st.session_state.visual_step == 0,
                        use_container_width=True,
                        key="previous_step"
                    ):

                        st.session_state.visual_step -= 1
                        st.rerun()

                with col_next:

                    if st.button(
                        "Berikutnya ➡",
                        disabled=st.session_state.visual_step >= total_steps - 1,
                        use_container_width=True,
                        key="next_step"
                    ):

                        st.session_state.visual_step += 1
                        st.rerun()

                step_number = st.session_state.visual_step

                current = trace_steps[step_number]

                st.divider()

                st.subheader("Detail Langkah Pencocokan")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Langkah",
                    f"{step_number + 1:,} / {total_steps:,}"
                )

                col2.metric(
                    "Posisi Awal Pola",
                    current["position"]
                )

                col3.metric(
                    "Perbandingan Dilakukan",
                    f"{step_number + 1:,}"
                )

                st.write(
                    f"**Indeks karakter teks:** "
                    f"{current['text_index']}"
                )

                st.write(
                    f"**Karakter pola ke:** "
                    f"{current['pattern_index'] + 1}"
                )

                st.write(
                    f"**Perbandingan:** "
                    f"`{current['text_char']}` dengan "
                    f"`{current['pattern_char']}`"
                )

                if current["matched"]:

                    st.success("Karakter cocok!")

                else:

                    st.error(
                        "Karakter tidak cocok. "
                        "Pola akan bergeser ke posisi berikutnya."
                    )

                render_visual_step(
                    search_result["description"],
                    search_result["keyword"],
                    current,
                    step_number,
                    total_steps
                )

                st.progress(
                    (step_number + 1) / total_steps,
                    text=(
                        f"Progres: {step_number + 1:,} "
                        f"dari {total_steps:,}"
                    )
                )

            else:

                st.warning(
                    "Tidak ada langkah pencocokan."
                )

        else:

            st.info(
                "Lakukan pencarian menggunakan mode "
                "Satu Destinasi untuk menggunakan visualisasi karakter."
            )


# ==========================================
# TAB 4 - KESIMPULAN
# ==========================================

with tab4:

    st.header("Kesimpulan")

    st.write(
        "Kesimpulan akan disusun berdasarkan hasil "
        "pengujian dan perbandingan kedua algoritma."
    )