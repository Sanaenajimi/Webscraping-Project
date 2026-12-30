"""Download a limited number of verified public PDF files from saved report indexes."""
import argparse
from pathlib import Path
from scraper_common import pdf_links, fetch, throttle

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("Deputies_page"))
    parser.add_argument("--max-pdfs", type=int, default=10, choices=range(1, 21), metavar="1..20")
    parser.add_argument("--delay", type=float, default=1.5)
    parser.add_argument("--confirm-live", action="store_true")
    args = parser.parse_args()
    if not args.confirm_live or args.delay < 1:
        parser.error("Review source terms/robots policy, pass --confirm-live and use delay >= 1 second.")
    attempted = 0
    for folder in sorted(args.input.iterdir()):
        source = folder/"report.html"
        if not (folder.is_dir() and folder.name.isdigit() and source.is_file()):
            continue
        for index, url in enumerate(pdf_links(source.read_text(encoding="utf-8")), start=1):
            if attempted >= args.max_pdfs:
                return
            attempted += 1
            throttle(args.delay)
            try:
                data = fetch(url, "pdf")
                (folder/f"report_{index:03d}.pdf").write_bytes(data)
            except (OSError, ValueError) as error:
                print(f"Skipped a report for {folder.name}: {type(error).__name__}")

if __name__ == "__main__":
    main()
