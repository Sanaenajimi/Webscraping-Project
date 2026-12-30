"""Extract only institutional fields from saved profiles; no network access."""
import argparse
import csv
from pathlib import Path
from scraper_common import public_profile

def extract_profiles(root):
    for folder in sorted(root.iterdir()):
        source = folder / "page.html"
        if folder.is_dir() and folder.name.isdigit() and source.is_file():
            yield {"id": folder.name, **public_profile(source.read_text(encoding="utf-8"))}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("Deputies_page"))
    parser.add_argument("--output", type=Path, default=Path("deputies.csv"))
    args = parser.parse_args()
    rows = list(extract_profiles(args.input))
    if not rows:
        raise RuntimeError("No saved profile pages found. Run Collect.py after reviewing its live-collection policy.")
    with args.output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["id", "name", "political_group"])
        writer.writeheader()
        writer.writerows(rows)

if __name__ == "__main__":
    main()
