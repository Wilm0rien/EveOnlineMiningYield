"""Command line: python -m eve_mining_yield {tables|residue} [options]."""

import argparse
import sys


def main(argv=None):
    parser = argparse.ArgumentParser(prog="eve-mining-yield", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("tables", help="print the markdown yield tables")
    p_res = sub.add_parser("residue", help="run the residue simulation and draw the graph")
    p_res.add_argument("--seed", type=int, default=None, help="random seed (reproducible run)")
    p_res.add_argument("--image", default="residue_graph.png", help="output PNG ('' for none)")
    args = parser.parse_args(argv)

    # Always write LF line endings so the output matches the golden files on Windows too.
    sys.stdout.reconfigure(newline="\n")
    if args.command == "tables":
        from .tables import render_all
        sys.stdout.write(render_all())
    elif args.command == "residue":
        from .residue import run
        sys.stdout.write(run(seed=args.seed, image_path=args.image or None))
    return 0


if __name__ == "__main__":
    sys.exit(main())
