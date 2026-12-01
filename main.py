"""Emit a single frozen sentence into ``entry.txt``, then prove it landed.

The destination folder is read from ``MAKEFUN_OUTPUT_DIR``; when that
variable is missing or blank the writer falls back to ``/output``. The
sentence goes to a throwaway sibling file first, is forced onto disk,
and is then moved into place, so nobody ever reads a partial entry.
The program leans on the standard library alone: no sockets, no dice.
"""
import os


ENTRY = "Toaster, 2026: a countertop shrine in which early humans ritually cremated bread twice a day, then scraped the ashes back onto the bread and called it breakfast."


MAX_CHARS = 280  # Gate: entry must be 1 to 280 characters.


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Park the payload in a scratch sibling first; the rename that follows
    # is one indivisible step, so the entry is either whole or absent.
    scratch_name = "entry.txt.part-%d" % os.getpid()
    scratch_path = os.path.join(out_dir, scratch_name)
    with open(scratch_path, "w", encoding="utf-8") as handle:
        handle.write(ENTRY)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(scratch_path, path)
    # Open the finished file again and confirm it is exactly the frozen
    # sentence: decodable text, something actually there, short enough.
    with open(path, encoding="utf-8") as handle:
        written = handle.read()
    if written != ENTRY:
        raise SystemExit("entry.txt does not match the frozen sentence")
    if not written or not written.strip() or len(written) > MAX_CHARS:
        raise SystemExit("entry.txt failed its read-back inspection")


if __name__ == "__main__":
    main()
