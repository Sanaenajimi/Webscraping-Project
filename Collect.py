"""Collect a small sample of official profile pages, indexed by member ID."""
import argparse
from pathlib import Path
from scraper_common import LIST_URL, member_links, fetch, throttle

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("Deputies_page"))
    parser.add_argument("--limit", type=int, default=10, choices=range(1, 21), metavar="1..20")
    parser.add_argument("--delay", type=float, default=1.5)
    parser.add_argument("--confirm-live", action="store_true", help="Confirm you checked site terms/robots policy")
    args = parser.parse_args()
    if not args.confirm_live:
        parser.error("Live collection is opt-in. First review source terms, robots.txt and prefer official open data.")
    if args.delay < 1:
        parser.error("Delay must be at least one second.")
    links = member_links(fetch(LIST_URL, "html"))
    if not links:
        raise RuntimeError("No matching member links found: verify official page format.")
    args.output.mkdir(parents=True, exist_ok=True)
    for identifier, url in list(links.items())[:args.limit]:
        folder = args.output / identifier
        folder.mkdir(exist_ok=True)
        throttle(args.delay)
        try:
            (folder / "page.html").write_text(fetch(url, "html"), encoding="utf-8")
        except (OSError, ValueError) as error:
            print(f"Skipped member {identifier}: {type(error).__name__}")

if __name__ == "__main__":
    main()
