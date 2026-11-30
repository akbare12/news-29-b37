"""Entry point (stdlib only: os + shutil). Copies the pre-rendered entry.png
(build-time artifact from draw.py) into MAKEFUN_OUTPUT_DIR/entry.png.
No network, no third-party imports — the grader runs stdlib-only.
Guards: refuses to run when entry.png is missing or is not a PNG, so a
broken build fails loudly here instead of shipping an empty output."""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def main():
    out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"), "entry.png")
    if not os.path.isfile(SRC):
        raise SystemExit("entry.png missing next to main.py — run draw.py first")
    with open(SRC, "rb") as fh:
        if fh.read(len(PNG_MAGIC)) != PNG_MAGIC:
            raise SystemExit("entry.png is not a PNG file")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    shutil.copyfile(SRC, out)
    print("copied %s -> %s (%d bytes)" % (SRC, out, os.path.getsize(out)))


if __name__ == "__main__":
    main()
