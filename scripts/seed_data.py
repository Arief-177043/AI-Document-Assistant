#!/usr/bin/env python3
"""
Uploads the sample documents in data/sample_documents/ into a running
instance of the AI Document Assistant via its REST API.

Usage:
    python scripts/seed_data.py [--base-url http://localhost:8000]
"""
import argparse
import pathlib
import sys

import requests

SAMPLE_DIR = pathlib.Path(__file__).resolve().parent.parent / "data" / "sample_documents"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://localhost:8000")
    args = parser.parse_args()

    if not SAMPLE_DIR.exists():
        print(f"Sample directory not found: {SAMPLE_DIR}", file=sys.stderr)
        sys.exit(1)

    files = sorted(SAMPLE_DIR.glob("*.txt"))
    if not files:
        print("No sample files found to upload.", file=sys.stderr)
        sys.exit(1)

    for file_path in files:
        with open(file_path, "rb") as f:
            resp = requests.post(
                f"{args.base_url}/api/v1/documents",
                files={"file": (file_path.name, f, "text/plain")},
                timeout=120,
            )
        if resp.status_code == 201:
            print(f"✔ Uploaded {file_path.name} -> {resp.json()['status']}")
        else:
            print(f"✘ Failed to upload {file_path.name}: {resp.status_code} {resp.text}")

    print("\nSeeding complete. Try asking a question, e.g.:")
    print('  curl -X POST %s/api/v1/query -H "Content-Type: application/json" \\' % args.base_url)
    print('       -d \'{"question": "How many PTO days do employees get?"}\'')


if __name__ == "__main__":
    main()
