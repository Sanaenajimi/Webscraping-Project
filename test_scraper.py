import unittest
from scraper_common import official_url, member_links, public_profile, report_link, pdf_links

class ParserTests(unittest.TestCase):
    def test_member_ids_and_origin(self):
        html = '<a class="other erpl_member-list-item-content" href="/meps/fr/123/A/home">A</a>' \
               '<a class="erpl_member-list-item-content" href="https://invalid.example/meps/fr/456/B/home">B</a>' \
               '<a class="erpl_member-list-item-content" href="/meps/fr/123/A/other">A</a>'
        self.assertEqual(member_links(html), {"123": "https://www.europarl.europa.eu/meps/fr/123/A/home"})
    def test_profile(self):
        html = '<a id="mep-mp3" title="EXAMPLE Name"></a><h3 class="sln-political-group-name"> Group A </h3>'
        self.assertEqual(public_profile(html), {"name": "EXAMPLE Name", "political_group": "Group A"})
    def test_reports_require_matching_member(self):
        html = '<a href="/meps/fr/456/B/main-activities/reports">B</a>' \
               '<a href="/meps/fr/123/A/main-activities/reports#detailedcardmep">A</a>'
        self.assertEqual(report_link(html, "123"), "https://www.europarl.europa.eu/meps/fr/123/A/main-activities/reports")
    def test_pdfs(self):
        html = '<a href="/doceo/document/example.pdf">one</a><a href="/doceo/document/example.pdf">duplicate</a>' \
               '<a href="https://invalid.example/doceo/document/example.pdf">external</a>'
        self.assertEqual(pdf_links(html), ["https://www.europarl.europa.eu/doceo/document/example.pdf"])
    def test_insecure_urls_rejected(self):
        for url in ("http://www.europarl.europa.eu/", "https://www.europarl.europa.eu.evil.example/"):
            with self.assertRaises(ValueError):
                official_url(url)

if __name__ == "__main__":
    unittest.main()
