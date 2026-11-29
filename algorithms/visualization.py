
def generate_matching_steps(text, pattern):
    """
    Membuat urutan langkah pencocokan karakter
    menggunakan konsep Naive String Matching.
    """

    if not pattern:
        return []

    text = str(text).lower()
    pattern = str(pattern).lower()

    n = len(text)
    m = len(pattern)

    steps = []

    for i in range(n - m + 1):
        for j in range(m):
            text_char = text[i + j]
            pattern_char = pattern[j]

            matched = text_char == pattern_char

            steps.append({
                "position": i,
                "text_index": i + j,
                "pattern_index": j,
                "text_char": text_char,
                "pattern_char": pattern_char,
                "matched": matched,
                "status": "Cocok" if matched else "Tidak cocok"
            })

            # Jika karakter berbeda, lanjut ke posisi berikutnya
            if not matched:
                break

    return steps
