"""cadroam command line: `cadroam convert part.step --to stl`, `cadroam measure part.step`, `cadroam usage`."""
from __future__ import annotations

import argparse
import json
import sys

from . import OUTPUT_FORMATS, CadroamError, Client, __version__


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="cadroam", description="Convert and measure CAD files with the CadRoam API.")
    ap.add_argument("--version", action="version", version=f"cadroam {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("convert", help="convert a CAD file to glb, stl, obj or json")
    c.add_argument("file")
    c.add_argument("--to", default="glb", choices=OUTPUT_FORMATS)
    c.add_argument("-o", "--output")
    c.add_argument("-f", "--force", action="store_true", help="overwrite the output file")
    m = sub.add_parser("measure", help="print bounding box, volume and area (uses one conversion)")
    m.add_argument("file")
    sub.add_parser("usage", help="show plan and remaining conversions")
    args = ap.parse_args(argv)

    client = Client()
    try:
        if args.cmd == "usage":
            print(json.dumps(client.usage(), indent=2))
        elif args.cmd == "measure":
            print(json.dumps(client.measure(args.file), indent=2))
        else:
            r = client.convert(args.file, to=args.to, output=args.output, overwrite=args.force)
            if r.output:
                print(f"Wrote {r.output} ({r.bytes_written:,} bytes)", file=sys.stderr)
            print(json.dumps(r.measurements, indent=2))
            if r.conversions_remaining is not None:
                print(f"Conversions remaining: {r.conversions_remaining}", file=sys.stderr)
    except CadroamError as exc:
        print(f"cadroam: {exc}", file=sys.stderr)
        if exc.retry_after:
            print(f"Retry after {exc.retry_after} s", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
