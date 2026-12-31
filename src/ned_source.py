import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from .base_source import BaseSource

class NedSource(BaseSource):
    name = "ned.gov.ng"
        start_urls = [
        "https://ned.gov.ng/theses/",
        "https://ned.gov.ng/dissertations/",
        "https://ned.gov.ng/journals/"
    ]
    base_url = "https://ned.gov.ng"
    pdf_regex = re.compile(r"https?://[^?\s]+\.pdf(?:\?|$)", re.IGNORECASE)

    def discover(self) -> set[str]:
        pdf_urls = set()
        for url in self.start_urls:
            try:
                r = requests.get(url, headers=self.headers, timeout=15)
                if r.status_code != 200:
                    continue
                soup = BeautifulSoup(r.text, "html.parser")
                for a in soup.find_all("a", href=True):
                    abs_url = urljoin(self.base_url, a["href"])
                    if self.pdf_regex.search(abs_url):
                        pdf_urls.add(abs_url)
            except Exception as e:
                print(f"Error crawling {url}: {e}")
        return pdf_urls
