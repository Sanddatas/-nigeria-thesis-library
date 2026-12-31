import re
import requests
from abc import ABC, abstractmethod

class BaseSource(ABC):
    """Base blueprint for all university and thesis library scrapers."""
    name: str
    start_urls: list[str]
    base_url: str

    @property
    def headers(self):
        return {"User-Agent": "NigeriaThesisBot/1.0 (+https://github.com/Sanddatas/nigeria-thesis-library)"}

    @abstractmethod
    def discover(self) -> set[str]:
        """Extract and return all absolute PDF URLs."""
        pass

    def is_valid_pdf(self, url: str) -> bool:
        """Verify if URL returns HTTP 200 OK and is accessible."""
        try:
            r = requests.head(url, headers=self.headers, timeout=10, allow_redirects=True)
            return r.status_code == 200
        except Exception:
            return False
