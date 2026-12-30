"""Small, testable helpers for public EU Parliament pages (no secrets needed)."""
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.request import Request, urlopen
import re
import time

BASE = "https://www.europarl.europa.eu"
LIST_URL = BASE + "/meps/fr/full-list/all"
USER_AGENT = "EducationalPortfolioScraper/1.0"
MAX_BYTES = 20 * 1024 * 1024

def official_url(href, base=BASE):
    parsed = urlsplit(urljoin(base, href))
    if (parsed.scheme != "https" or parsed.hostname != "www.europarl.europa.eu"
            or parsed.username or parsed.password or parsed.port not in (None, 443)):
        raise ValueError("Unexpected URL origin")
    return urlunsplit((parsed.scheme, parsed.netloc, parsed.path, parsed.query, ""))

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.groups = []
        self._link = None
        self._group = None
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a":
            self._link = (attrs, [])
        elif tag == "h3" and "sln-political-group-name" in attrs.get("class", "").split():
            self._group = []
    def handle_data(self, data):
        if self._link is not None:
            self._link[1].append(data)
        if self._group is not None:
            self._group.append(data)
    def handle_endtag(self, tag):
        if tag == "a" and self._link is not None:
            attrs, chunks = self._link
            self.links.append((attrs, " ".join("".join(chunks).split())))
            self._link = None
        elif tag == "h3" and self._group is not None:
            self.groups.append(" ".join("".join(self._group).split()))
            self._group = None

def parse_html(html):
    parser = PageParser()
    parser.feed(html)
    return parser

def member_id(url):
    path = urlsplit(url).path
    match = re.match(r"^/meps/fr/(\d+)(?:/|$)", path)
    return match.group(1) if match else None

def member_links(html):
    found = {}
    for attrs, _ in parse_html(html).links:
        if "erpl_member-list-item-content" not in attrs.get("class", "").split():
            continue
        try:
            url = official_url(attrs.get("href", ""), LIST_URL)
        except ValueError:
            continue
        identifier = member_id(url)
        if identifier:
            found.setdefault(identifier, url)
    return found

def public_profile(html):
    page = parse_html(html)
    name = next((attrs.get("title", "") or text for attrs, text in page.links
                 if attrs.get("id") == "mep-mp3"), "")
    # Limit the demo to useful institutional information. Do not retain email or birth date.
    return {"name": name, "political_group": next(iter(page.groups), "")}

def report_link(html, identifier):
    for attrs, _ in parse_html(html).links:
        try:
            url = official_url(attrs.get("href", ""))
        except ValueError:
            continue
        if member_id(url) == identifier and urlsplit(url).path.endswith("/main-activities/reports"):
            return url
    return None

def pdf_links(html):
    urls = []
    for attrs, _ in parse_html(html).links:
        try:
            url = official_url(attrs.get("href", ""))
        except ValueError:
            continue
        path = urlsplit(url).path
        if path.startswith("/doceo/document/") and path.lower().endswith(".pdf") and url not in urls:
            urls.append(url)
    return urls

def fetch(url, expected, timeout=15):
    url = official_url(url)
    req = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=timeout) as response:
        official_url(response.geturl())
        content_type = response.headers.get_content_type()
        if response.status != 200:
            raise ValueError(f"Unexpected HTTP status: {response.status}")
        if expected == "html" and content_type not in ("text/html", "application/xhtml+xml"):
            raise ValueError("Expected HTML")
        if expected == "pdf" and content_type not in ("application/pdf", "application/octet-stream"):
            raise ValueError("Expected PDF content-type")
        data = response.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("Response exceeds the size limit")
        if expected == "pdf":
            if not data.startswith(b"%PDF-"):
                raise ValueError("Invalid PDF signature")
            return data
        return data.decode(response.headers.get_content_charset() or "utf-8", errors="replace")

def throttle(seconds):
    if seconds < 1:
        raise ValueError("Use a delay of at least one second")
    time.sleep(seconds)
