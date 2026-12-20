import re
from collections import Counter

MARGIN = re.compile(r"^[A-H]$")
PAGE_NUM = re.compile(r"^\d{1,4}$")
RUNNING = re.compile(r"^(SUPREME COURT REPORTS|\[\d{4}\]\s*\d+\s*S\.C\.R\..*)$", re.I)
PARA = re.compile(r"^[ \t]*(\d{1,3})\.[ \t]+(?=\S)", re.M)
NUMBERED_LINE = re.compile(r"^\d{1,3}\.")
FOOTNOTE = re.compile(r"^\d{1,2}\s+[“\"‘]")
TAIL = re.compile(r"Headnotes prepared by", re.I)
MAX_GAP = 3  # tolerate up to 2 missing paragraph numbers in a row


def clean(text: str) -> str:
    stripped = [line.strip() for line in text.splitlines()]
    counts = Counter(s for s in stripped if 8 <= len(s) <= 90)
    repeated = {s for s, c in counts.items() if c >= 3 and not NUMBERED_LINE.match(s)}
    keep = []
    for line in text.splitlines():
        s = line.strip()
        if MARGIN.match(s) or PAGE_NUM.match(s) or RUNNING.match(s) or s in repeated or FOOTNOTE.match(s):
            continue
        keep.append(line)
    return "\n".join(keep)


def longest_chain(cands: list[tuple[int, int, int]]) -> list[tuple[int, int, int]]:
    """cands: (para_no, match_start, text_start). Longest increasing run where each
    step is +1..+MAX_GAP, in document order."""
    if not cands:
        return []
    n = len(cands)
    length = [1] * n
    prev = [-1] * n
    for i in range(n):
        for j in range(i):
            d = cands[i][0] - cands[j][0]
            if 1 <= d <= MAX_GAP and length[j] + 1 > length[i]:
                length[i] = length[j] + 1
                prev[i] = j
    end = max(range(n), key=lambda i: (length[i], cands[i][0]))
    chain = []
    while end != -1:
        chain.append(cands[end])
        end = prev[end]
    return chain[::-1]


def _flat(s: str) -> str:
    return re.sub(r"\s*\n\s*", " ", s).strip()


def parse_judgment(raw: str) -> dict:
    text = clean(raw)
    m = TAIL.search(text)
    if m:
        text = text[: m.start()]

    cands = [(int(x.group(1)), x.start(), x.end()) for x in PARA.finditer(text)]
    chain = longest_chain(cands)
    if len(chain) < 3:
        return dict(header=_flat(text), paragraphs=[], quality="none",
                    first=None, last=None, found=0, gaps=0)

    paragraphs = []
    for k, (num, start, tstart) in enumerate(chain):
        end = chain[k + 1][1] if k + 1 < len(chain) else len(text)
        paragraphs.append((num, _flat(text[tstart:end])))

    first, last, found = chain[0][0], chain[-1][0], len(chain)
    span = last - first + 1
    gaps = span - found
    quality = "good" if found / span >= 0.9 and first <= 3 else "partial"
    return dict(
        header=_flat(text[: chain[0][1]]),  # headnote, counsel etc. NOT citable
        paragraphs=paragraphs,
        quality=quality,
        first=first,
        last=last,
        found=found,
        gaps=gaps,
    )
