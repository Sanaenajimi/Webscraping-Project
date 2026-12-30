# European Parliament public-document collection (educational prototype)

This small Python project demonstrates a reproducible extraction workflow: collect a limited sample of public official profiles, parse institutional fields, identify report pages and download a bounded number of genuine PDFs. It does not collect contact details or dates of birth in its structured output.

## Offline validation (recommended)
Python 3.10+; only the standard library is required.
```bash
python -m unittest -v test_scraper.py
```

The tests use synthetic HTML fixtures. They verify member-ID folder mapping, origin restrictions, profile extraction, report selection and PDF link deduplication. No external scraping is required for tests.

## Optional live run
Review official site terms, robots.txt and available open-data services before running. Prefer the official open-data portal/API; only collect what is necessary. Limit and space requests. The live workflow is explicitly opt-in and was not executed as part of the current validation.

```bash
python Collect.py --limit 5 --confirm-live
python Pattern.py
python report_collector.py --limit 5 --confirm-live
python report_pdf_collector.py --max-pdfs 5 --confirm-live
```

The outputs are local and git-ignored; remove raw downloaded HTML after extracting institutional fields if it is no longer needed. HTML selectors depend on the official website structure and may require updating if it changes. HTTP status, response size/type, PDF signatures and HTTPS origin are checked; a failed item is skipped. No API credentials are required.
