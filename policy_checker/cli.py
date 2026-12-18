"""Command-line interface for the policy claim checker."""
import argparse
import json
from pathlib import Path
from .checker import check_answer


def main():
    parser = argparse.ArgumentParser(description="Check answer claims against a reference text.")
    parser.add_argument("--reference", required=True, help="Path to reference policy text file")
    parser.add_argument("--answer", required=True, help="Path to answer text file")
    args = parser.parse_args()

    reference = Path(args.reference).read_text(encoding="utf-8")
    answer = Path(args.answer).read_text(encoding="utf-8")
    print(json.dumps(check_answer(reference, answer), indent=2))


if __name__ == "__main__":
    main()
