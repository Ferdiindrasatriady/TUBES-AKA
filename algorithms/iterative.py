
def naive_string_matching_iterative(text, pattern):
    """
    Naive String Matching iteratif.
    Mengembalikan seluruh posisi kecocokan.
    """
    return naive_string_matching_iterative_detailed(text, pattern)["positions"]


def naive_string_matching_iterative_detailed(text, pattern):
    """
    Versi iteratif dengan informasi:
    - posisi kecocokan
    - jumlah perbandingan karakter
    - jumlah pergeseran pola
    """

    if not pattern:
        return {
            "positions": [],
            "comparisons": 0,
            "shifts": 0
        }

    text = str(text).lower()
    pattern = str(pattern).lower()

    n = len(text)
    m = len(pattern)

    positions = []
    comparisons = 0
    shifts = max(0, n - m + 1)

    for i in range(shifts):
        j = 0

        while j < m:
            comparisons += 1

            if text[i + j] != pattern[j]:
                break

            j += 1

        if j == m:
            positions.append(i)

    return {
        "positions": positions,
        "comparisons": comparisons,
        "shifts": shifts
    }
