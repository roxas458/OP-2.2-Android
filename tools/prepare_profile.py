"""Produce a candidate Android fsgame.ltx from an existing copy, without modifying it."""
import argparse
import re
from pathlib import Path

def adapt(data):
    # Keep original byte encoding and all other aliases; replace only app-data root.
    if b"\x00" in data:
        raise ValueError("unsupported UTF-16/binary config")
    lines = data.splitlines(keepends=True)
    found = 0
    result = []
    for line in lines:
        if re.match(rb"^\s*\$app_data_root\$\s*=", line, re.I):
            found += 1
            eol = b"\r\n" if line.endswith(b"\r\n") else (b"\n" if line.endswith(b"\n") else b"")
            line = b"$app_data_root$ = true| false| $fs_root$| _appdata_" + eol
        result.append(line)
    if found != 1:
        raise ValueError("expected exactly one app_data_root alias")
    return b"".join(result)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = adapt(args.original.read_bytes())
    # Exclusive creation: never replace an existing config.
    with args.output.open("xb") as file:
        file.write(data)
    print("Candidate created; inspect remaining Windows paths and validate on device.")

if __name__ == "__main__":
    main()
