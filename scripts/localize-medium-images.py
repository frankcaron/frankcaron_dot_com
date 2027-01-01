#!/usr/bin/env python3
"""Copy Medium-hosted post images into img/blogs/ and point the posts at them.

Run from anywhere on a normal home connection (Medium blocks cloud servers):
    python3 scripts/localize-medium-images.py

Needs only Python 3 and curl. Safe to re-run: a post's image link changes only
after that image has been downloaded and checked; failures are left as they were.
"""
import hashlib, html, pathlib, re, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "img" / "blogs"
SRC = re.compile(r'(<img\b[^>]*?\ssrc=")(https://cdn-images-1\.medium\.com/[^"]+)(")')


def kind(data):
    if data.startswith(b"\x89PNG\r\n\x1a\n"): return ".png"
    if data.startswith(b"\xff\xd8\xff"): return ".jpg"
    if data[:6] in (b"GIF87a", b"GIF89a"): return ".gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP": return ".webp"
    return None


def fetch(url):
    """Return (file name, error). Saves the image when it is a real one."""
    url = html.unescape(url)
    last = url.split("?")[0].rsplit("/", 1)[-1]
    stem = re.sub(r"\.(png|jpe?g|gif|webp)$", "", last, flags=re.I).split("*")[-1]
    if "/proxy/" in url or not re.fullmatch(r"[\w.-]{6,80}", stem):
        stem = hashlib.sha1(url.encode()).hexdigest()[:16]
    for ext in (".png", ".jpg", ".gif", ".webp"):
        if (OUT / (stem + ext)).exists():
            return stem + ext, None
    r = subprocess.run(["curl", "-sSL", "--fail", "--max-time", "60", url], capture_output=True)
    if r.returncode:
        return None, r.stderr.decode(errors="replace").strip()
    ext = kind(r.stdout)
    if not ext:
        return None, "the reply was not an image"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / (stem + ext)).write_bytes(r.stdout)
    time.sleep(0.5)  # be polite to Medium
    return stem + ext, None


def main():
    posts = {p: p.read_bytes().decode("utf-8") for p in sorted((ROOT / "blogs").glob("*.html"))}
    urls = sorted({m[1] for text in posts.values() for m in SRC.findall(text)})
    print(f"{len(urls)} Medium images to copy")
    done, failed = {}, []
    for n, url in enumerate(urls, 1):
        name, err = fetch(url)
        print(f"[{n}/{len(urls)}] {name or 'FAILED: ' + err}", flush=True)
        if name:
            done[url] = name
        else:
            failed.append(url)
            if len(failed) == 5 and not done:
                sys.exit("The first 5 downloads all failed, so Medium is probably blocking this connection too. Nothing was changed.")
    for p, text in posts.items():
        new = SRC.sub(lambda m: m[1] + "/img/blogs/" + done[m[2]] + m[3] if m[2] in done else m[0], text)
        if new != text:
            p.write_bytes(new.encode("utf-8"))
    print(f"\nCopied {len(done)}, failed {len(failed)}")
    for u in failed:
        print("  still on Medium:", u)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
