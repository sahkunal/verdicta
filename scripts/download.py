import sys
import tarfile
from pathlib import Path

import httpx

BASE = "https://indian-supreme-court-judgments.s3.amazonaws.com"


def main(year: int, confirm: bool) -> None:
    url = f"{BASE}/data/tar/year={year}/english/english.tar"
    out = Path(f"data/raw/tar/{year}_english.tar")
    out.parent.mkdir(parents=True, exist_ok=True)

    head = httpx.head(url, follow_redirects=True, timeout=30)
    head.raise_for_status()
    size = int(head.headers["content-length"])
    print(f"{url}\nsize: {size / 1e6:.1f} MB")

    if out.exists() and out.stat().st_size == size:
        print("already downloaded")
    elif not confirm:
        print("re-run with --yes to download")
        return
    else:
        with httpx.stream("GET", url, follow_redirects=True, timeout=None) as r:
            r.raise_for_status()
            with open(out, "wb") as f:
                for chunk in r.iter_bytes(1 << 20):
                    f.write(chunk)
        print("downloaded", out)

    with tarfile.open(out) as t:
        names = t.getnames()
    print("members:", len(names))
    print("first 8:", names[:8])


if __name__ == "__main__":
    main(int(sys.argv[1]), "--yes" in sys.argv)
