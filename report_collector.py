"""Retrieve report-index pages for a previously collected small sample."""
import argparse
from pathlib import Path
from scraper_common import report_link, fetch, throttle

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("Deputies_page"))
    parser.add_argument("--limit", type=int, default=10, choices=range(1, 21), metavar="1..20")
    parser.add_argument("--delay", type=float, default=1.5)
    parser.add_argument("--confirm-live", action="store_true")
    args = parser.parse_args()
    if not args.confirm_live or args.delay < 1:
        parser.error("Review source terms/robots policy, pass --confirm-live and use delay >= 1 second.")
    folders = [p for p in sorted(args.input.iterdir()) if p.is_dir() and p.name.isdigit() and (p/"page.html").is_file()]
    for folder in folders[:args.limit]:
        url = report_link((folder/"page.html").read_text(encoding="utf-8"), folder.name)
        if not url:
            continue
        throttle(args.delay)
        try:
            (folder/"report.html").write_text(fetch(url, "html"), encoding="utf-8")
        except (OSError, ValueError) as error:
            print(f"Skipped reports for {folder.name}: {type(error).__name__}")

if __name__ == "__main__":
    main()
