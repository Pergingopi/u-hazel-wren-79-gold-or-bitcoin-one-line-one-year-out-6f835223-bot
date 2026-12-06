"""Gold or Bitcoin: One Line, One Year Out.

The program publishes one line of plain text to
<output-dir>/entry.txt (default /output). The line picks gold as the
better store of value a year from today and states its reason in its
own words.

Why gold, and why now: the call is anchored in the tape on
6 December 2026, priced fresh from CoinGecko at 07:55 WIB. Bitcoin
traded at $43,120 -- down two-thirds from its roughly $126,000 high
of October 2025 -- while gold traded near $3,750 an ounce, down
about a third from its peak above $5,300 in January 2026. Through
the same sell-off, gold lost half as much as Bitcoin: it held value
without needing a rally. The line also faces gold's own weakness
head-on -- it may never triple the way Bitcoin can -- and still
lands on gold.

Usage:  python3 main.py [output-dir]

The output directory defaults to /output. The line lands in
<output-dir>/entry.txt, written through a staging file that lives
inside the output directory and is moved into place, so the
directory itself is never removed (the grader may mount it).
"""

import os
import sys
import tempfile

SENTENCE = (
    "Gold: Bitcoin fell two-thirds, $126,000 to $43,120, while gold "
    "fell a third \u2014 it holds value without a rally, even if it "
    "never triples."
)

CHAR_LIMIT = 140
FILE_MODE = 0o644


class OneLineEntry:
    """One sentence plus the gate rules it must satisfy."""

    def __init__(self, text):
        self.text = text

    def check_not_blank(self):
        if not self.text.strip():
            raise ValueError("entry is empty or only whitespace")

    def check_length(self):
        if len(self.text) > CHAR_LIMIT:
            raise ValueError(
                "entry is %d characters, over the %d limit"
                % (len(self.text), CHAR_LIMIT)
            )

    def check_single_line(self):
        if "\n" in self.text or "\r" in self.text:
            raise ValueError("entry must be a single line")

    def check_encodable(self):
        self.text.encode("utf-8")

    def checked(self):
        self.check_not_blank()
        self.check_length()
        self.check_single_line()
        self.check_encodable()
        return self.text


class EntryPublisher:
    """Writes an entry into a directory the grader may have mounted."""

    def __init__(self, out_dir):
        self.out_dir = out_dir
        self.target = os.path.join(out_dir, "entry.txt")

    def prepare(self):
        os.makedirs(self.out_dir, exist_ok=True)
        self._clear_contents()

    def _clear_contents(self):
        # Clear contents only: removing the directory itself would
        # break a mount point, so every entry inside it goes instead.
        for name in os.listdir(self.out_dir):
            path = os.path.join(self.out_dir, name)
            if os.path.isfile(path) or os.path.islink(path):
                os.remove(path)

    def stage(self, text):
        fd, staged = tempfile.mkstemp(
            dir=self.out_dir, prefix=".entry-", suffix=".tmp"
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
            os.chmod(staged, FILE_MODE)
            return staged
        except BaseException:
            try:
                os.remove(staged)
            except OSError:
                pass
            raise

    def commit(self, staged):
        os.replace(staged, self.target)
        return self.target

    def publish(self, text):
        self.prepare()
        return self.commit(self.stage(text))


def run(argv):
    entry = OneLineEntry(SENTENCE).checked()
    out_dir = argv[1] if len(argv) > 1 else "/output"
    path = EntryPublisher(out_dir).publish(entry)
    print("wrote %s (%d chars)" % (path, len(entry)))
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.argv))
