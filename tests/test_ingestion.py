from app.ingestion.parser import parse_judgment

HEADER = "SUNEETHA NARREDDY v. Y S AVINASH REDDY"


def test_basic_paragraphs_and_page_numbers_removed():
    raw = "A\nB\nHeadnote text.\n1. First paragraph\ncontinues here.\n2. Second.\n1147\n3. Third.\n4. Fourth.\n"
    r = parse_judgment(raw)
    assert r["quality"] == "good"
    assert [n for n, _ in r["paragraphs"]] == [1, 2, 3, 4]
    assert r["paragraphs"][0][1] == "First paragraph continues here."
    assert "1147" not in r["paragraphs"][2][1]


def test_tolerates_small_gap():
    raw = "\n".join(f"{n}. Paragraph {n} text." for n in (1, 2, 3, 5, 6))
    r = parse_judgment(raw)
    assert r["found"] == 5 and r["gaps"] == 1


def test_running_header_and_footnote_removed():
    raw = (
        f"1. Start of a sentence\n{HEADER}\nbroken by a page\n"
        f'2. Second.\n1 “CrPC”\n{HEADER}\n3. Third.\n{HEADER}\n4. Fourth.\n'
    )
    r = parse_judgment(raw)
    joined = " ".join(t for _, t in r["paragraphs"])
    assert "SUNEETHA" not in joined
    assert "CrPC" not in joined
