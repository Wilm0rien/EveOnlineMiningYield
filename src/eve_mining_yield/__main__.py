"""Command line: python -m eve_mining_yield {tables|residue|readme} [options]."""

import argparse
import sys


def main(argv=None):
    parser = argparse.ArgumentParser(prog="eve-mining-yield", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p_tab = sub.add_parser("tables", help="print the markdown yield tables")
    p_tab.add_argument("--skills", metavar="JSON",
                       help='skill levels, e.g. {"Mining Barge": 4, "Exhumers": 3}; unlisted skills are V')
    p_res = sub.add_parser("residue", help="run the residue simulation and draw the graph")
    p_res.add_argument("--seed", type=int, default=1, help="random seed (default 1, the README run)")
    p_res.add_argument("--image", default="residue_graph.png", help="output PNG ('' for none)")
    p_readme = sub.add_parser("readme", help="regenerate the tables and the residue report in README.md")
    p_readme.add_argument("--path", default="README.md")
    p_readme.add_argument("--check", action="store_true", help="only check; exit code 1 if README.md is stale")
    args = parser.parse_args(argv)

    # Always write LF line endings so the output matches the golden files on Windows too.
    sys.stdout.reconfigure(newline="\n")
    if args.command == "tables":
        from .model import ALL_V, Skills
        from .tables import render_all
        skills = Skills.load(args.skills) if args.skills else ALL_V
        sys.stdout.write(render_all(skills))
    elif args.command == "residue":
        from .residue import run
        sys.stdout.write(run(seed=args.seed, image_path=args.image or None))
    elif args.command == "readme":
        from .readme import update
        fresh = update(args.path, check=args.check)
        if args.check and not fresh:
            sys.stderr.write("%s is out of date: run python -m eve_mining_yield readme\n" % args.path)
            return 1
        sys.stdout.write("%s %s\n" % (args.path, "is up to date" if fresh else "updated"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
