from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

from bs4 import BeautifulSoup
from httpx import Client

from backend.config import settings


def _normalize_url(url: str) -> str:
    url = url.strip()
    if not re.match(r"^https?://", url, flags=re.IGNORECASE):
        url = "https://" + url
    return url


@dataclass
class ParserService:
    mode: Literal["http", "selenium"] = "selenium"

    def _parse_html(self, url: str, html: str) -> dict:
        soup = BeautifulSoup(html, "html.parser")
        title = (soup.title.get_text(strip=True) if soup.title else None) or None
        h1_tag = soup.find("h1")
        h1 = (h1_tag.get_text(strip=True) if h1_tag else None) or None
        p_tag = soup.find("p")
        first_paragraph = (p_tag.get_text(" ", strip=True) if p_tag else None) or None
        return {
            "url": url,
            "title": title,
            "h1": h1,
            "first_paragraph": first_paragraph,
        }

    def fetch(self, url: str) -> dict:
        url = _normalize_url(url)
        if self.mode == "http":
            with Client(follow_redirects=True, timeout=20) as client:
                r = client.get(url, headers={"User-Agent": "Mozilla/5.0"})
                r.raise_for_status()
                return self._parse_html(url, r.text)

        # Selenium mode (HW step 4)
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            from selenium.webdriver.chrome.service import Service as ChromeService
            from webdriver_manager.chrome import ChromeDriverManager
        except Exception as e:
            raise RuntimeError(
                "Selenium is not installed yet. Run `pip install -r requirements.txt` and retry."
            ) from e

        options = Options()
        if settings.selenium_headless:
            options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1400,900")
        options.add_argument("--log-level=3")

        driver = webdriver.Chrome(
            options=options,
            service=ChromeService(ChromeDriverManager().install()),
        )
        try:
            driver.get(url)
            html = driver.page_source or ""
            return self._parse_html(url, html)
        finally:
            try:
                driver.quit()
            except Exception:
                pass

