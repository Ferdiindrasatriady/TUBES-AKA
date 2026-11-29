
def naive_string_matching_recursive(text, pattern):
    """
    Naive String Matching rekursif.
    Mengembalikan seluruh posisi kecocokan.
    """
    return naive_string_matching_recursive_detailed(text, pattern)["positions"]


def naive_string_matching_recursive_detailed(text, pattern):
    """
    Versi rekursif dengan pembagian rentang posisi pencarian.
    Mengembalikan posisi, jumlah perbandingan, dan jumlah pergeseran.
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

    def match_at(start, j):
        nonlocal comparisons

        if j == m:
            return True

        comparisons += 1

        if text[start + j] != pattern[j]:
            return False

        return match_at(start, j + 1)

    def search_range(left, right):
        if left > right:
            return

        middle = (left + right) // 2

        if match_at(middle, 0):
            positions.append(middle)

        search_range(left, middle - 1)
        search_range(middle + 1, right)

    if shifts > 0:
        search_range(0, shifts - 1)

    positions.sort()

    return {
        "positions": positions,
        "comparisons": comparisons,
        "shifts": shifts
    }
