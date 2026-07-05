"""
Simple CLI to demo the Poojaghar Ritual Engine.

Usage:
    python cli.py list
    python cli.py guide "Ganesh Puja" --region marathi
    python cli.py upcoming
    python cli.py festival "Diwali (Lakshmi Puja)"
"""

import argparse
import json

from ritual_engine import RitualEngine


def main():
    parser = argparse.ArgumentParser(description="Poojaghar Ritual Engine CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="List all available rituals")

    guide_p = sub.add_parser("guide", help="Get a ritual guide")
    guide_p.add_argument("ritual", help="Ritual name, e.g. 'Ganesh Puja'")
    guide_p.add_argument("--region", default=None, help="Regional tradition, e.g. 'marathi'")

    sub.add_parser("upcoming", help="Show upcoming festivals")

    fest_p = sub.add_parser("festival", help="Get festival + linked ritual guide")
    fest_p.add_argument("name", help="Festival name")
    fest_p.add_argument("--region", default=None)

    args = parser.parse_args()
    engine = RitualEngine()

    if args.command == "list":
        print(json.dumps(engine.list_rituals(), indent=2))

    elif args.command == "guide":
        guide = engine.get_ritual_guide(args.ritual, args.region)
        print(json.dumps(guide, indent=2, ensure_ascii=False))

    elif args.command == "upcoming":
        print(json.dumps(engine.upcoming_festivals(), indent=2))

    elif args.command == "festival":
        result = engine.festival_with_ritual(args.name, args.region)
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
