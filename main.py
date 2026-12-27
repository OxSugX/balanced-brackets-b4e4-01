"""Balanced brackets checker.

Reads the single .in file from the input directory and writes one
lowercase true/false verdict per input line to the matching .out file.
Only the six bracket characters ()[]{} count; every other byte is
ignored. A line is balanced when each opener is closed later on the
same line by the matching kind, in reverse order of opening.
Lines end at LF and nowhere else, so the file is split on b"\\n" only
(never splitlines, which would also break on VT, FF, U+0085, U+2028).
"""

import os

# Bytes that are not brackets, deleted in C speed by bytes.translate.
_NON_BRACKETS = bytes(b for b in range(256) if b not in b"()[]{}")
_OPENERS = b"([{"
_MATCHING_OPENER = {41: 40, 93: 91, 125: 123}  # ) -> (, ] -> [, } -> {


def is_balanced(line: bytes) -> bool:
    """Return True when the brackets on one line nest correctly."""
    stack = bytearray()
    for byte in line.translate(None, _NON_BRACKETS):
        if byte in _OPENERS:
            stack.append(byte)
        elif not stack or stack.pop() != _MATCHING_OPENER[byte]:
            return False
    return not stack


def main() -> None:
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    names = sorted(name for name in os.listdir(input_dir) if name.endswith(".in"))
    if not os.path.isdir(output_dir):
        os.makedirs(output_dir)
        os.chmod(output_dir, 0o755)

    for name in names:
        with open(os.path.join(input_dir, name), "rb") as handle:
            data = handle.read()
        lines = data.split(b"\n")
        if lines and lines[-1] == b"":
            # The file ends with one trailing LF; no line follows it.
            lines.pop()
        # Local binding keeps the 500,000-line case well inside its cap.
        check = is_balanced
        verdicts = [b"true" if check(line) else b"false" for line in lines]
        out_name = name[: -len(".in")] + ".out"
        with open(os.path.join(output_dir, out_name), "wb") as handle:
            if verdicts:
                handle.write(b"\n".join(verdicts) + b"\n")


if __name__ == "__main__":
    main()
