from dataclasses import dataclass
from typing import Dict, Set, Optional
from collections import deque
from urllib.parse import urljoin, urlparse

from playwright.sync_api import sync_playwright


@dataclass
class CrawlConfig:
    max_depth: int = 3
    max_pages: int = 50
    same_host_only: bool = True
    auth: Optional[dict] = None  # {username, password, token} etc.


@dataclass
class PageNode:
    url: str
    title: Optional[str]
    depth: int
    links: Set[str]


class SiteCrawler:
    def __init__(self, start_url: str, config: CrawlConfig):
        self.start_url = start_url
        self.config = config
        self.start_host = urlparse(start_url).netloc

    def _is_internal(self, url: str) -> bool:
        if not self.config.same_host_only:
            return True
        parsed = urlparse(url)
        return parsed.netloc in ("", self.start_host)

    def _normalize_url(self, base: str, href: str) -> Optional[str]:
        if not href:
            return None
        href = href.strip()
        if href.startswith("#") or href.startswith("javascript:") or href.startswith("mailto:"):
            return None
        absolute = urljoin(base, href)
        return absolute

    def _apply_auth(self, context):
        if not self.config.auth:
            return
        pass

    def crawl(self) -> Dict[str, PageNode]:
        visited = set()
        pages: Dict[str, PageNode] = {}

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context()
            self._apply_auth(context)

            queue = deque([(self.start_url, 0)])

            while queue and len(pages) < self.config.max_pages:
                current_url, depth = queue.popleft()

                if current_url in visited:
                    continue
                if depth > self.config.max_depth:
                    continue

                visited.add(current_url)
                page = context.new_page()
                try:
                    page.goto(current_url, wait_until="networkidle", timeout=15000)
                except Exception:
                    page.close()
                    continue

                title = page.title()
                anchors = page.query_selector_all("a[href]")
                links: Set[str] = set()

                for a in anchors:
                    href = a.get_attribute("href")
                    normalized = self._normalize_url(current_url, href)
                    if not normalized:
                        continue
                    if not self._is_internal(normalized):
                        continue
                    links.add(normalized)

                pages[current_url] = PageNode(
                    url=current_url,
                    title=title,
                    depth=depth,
                    links=links,
                )

                for link in links:
                    if link not in visited:
                        queue.append((link, depth + 1))

                page.close()

            browser.close()

        return pages
