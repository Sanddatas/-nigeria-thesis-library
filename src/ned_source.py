import re
import time
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

from .base_source import BaseSource


class NedSource(BaseSource):
    """Collects public PDF links (no downloads) from ned.gov.ng."""

    name = "ned.gov.ng"
    base_url = "https://ned.gov.ng"
    start_urls = [
        "https://ned.gov.ng/theses/",
        "https://ned.gov.ng/dissertations/",
        "https://ned.gov.ng/journals/",
    ]
    pdf_regex = re.compile(r"https?://[^?\s]+\.pdf(?:\?|$)", re.IGNORECASE)

    def _load_robots(self):
        """Return the site's robots rules, or None if they cannot be checked."""
        robots = RobotFileParser()
        try:
            r = requests.get(urljoin(self.base_url, "/robots.txt"),
                             headers=self.headers, timeout=15)
        except requests.RequestException as e:
            print(f"Could not read robots.txt: {e}")
            return None
        if r.status_code in (404, 410):
            robots.parse([])  # no rules published
        elif r.status_code == 200:
            robots.parse(r.text.splitlines())
        else:
            print(f"robots.txt returned {r.status_code}; not crawling")
            return None
        return robots

    def discover(self) -> set[str]:
        pdf_urls: set[str] = set()
        robots = self._load_robots()
        if robots is None:
            return pdf_urls

        for url in self.start_urls:
            if not robots.can_fetch(self.headers["User-Agent"], url):
                print(f"Blocked by robots.txt: {url}")
                continue
            try:
                r = requests.get(url, headers=self.headers, timeout=15)
            except requests.RequestException as e:
                print(f"Error crawling {url}: {e}")
                continue

            if r.status_code != 200:
                print(f"{url} returned {r.status_code}")
                continue

            soup = BeautifulSoup(r.text, "html.parser")
            found = {urljoin(r.url, a["href"])
                     for a in soup.find_all("a", href=True)}
            found = {link for link in found if self.pdf_regex.search(link)}
            print(f"{url}: {len(found)} PDF links")
            pdf_urls |= found
            time.sleep(3)  # pause between pages

        return pdf_urls
