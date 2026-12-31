#!/usr/bin/env python3
"""Are the repeated paths inside a zip the same bytes?

The PLA's on-demand archive COM_CosmoParams_base-plikHM_R3.01.zip holds 1003
entries under 967 distinct names. `unzip` stops on the first repeat and asks which
copy to keep; answering "overwrite" is only safe if the copies agree, and that is a
fact to check rather than to hope for. Compares CRC-32 and uncompressed size, which
is what the central directory records without decompressing 1.7 GB.

Usage:
    check_zip_duplicates.py <path-to-zip>
Exit status 0 if every repeated path is identical, 1 otherwise.
"""
import collections
import sys
import zipfile
from pathlib import Path


def main(path: Path) -> int:
    with zipfile.ZipFile(path) as z:
        by_name = collections.defaultdict(list)
        for info in z.infolist():
            by_name[info.filename].append(info)
        entries = sum(len(v) for v in by_name.values())

    dups = {k: v for k, v in by_name.items() if len(v) > 1}
    differing = {k: v for k, v in dups.items()
                 if len({(i.CRC, i.file_size) for i in v}) > 1}

    print(f"{path.name}: {entries} entries, {len(by_name)} distinct names, "
          f"{len(dups)} repeated")
    if dups:
        dirs = sorted({k.split("/")[1] for k in dups if "/" in k})
        print(f"  repeats confined to: {', '.join(dirs)}")
    for name in sorted(differing):
        print(f"  DIFFERS: {name}")
    print(f"  identical: {len(dups) - len(differing)}   differing: {len(differing)}")
    return 1 if differing else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    sys.exit(main(Path(sys.argv[1])))
