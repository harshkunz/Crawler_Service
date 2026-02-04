from dataclasses import dataclass
from typing import Dict, Set, List, Any
from collections import Counter

from service import PageNode

@dataclass
class FlowNode:
    id: str
    url: str
    title: str


@dataclass
class FlowEdge:
    source: str
    target: str
    type: str   # "local" or "global"

class FlowExtractor:
    """
    Converts PageNode graph into simplified user-flow graph.
    Separates:
      - Local page-to-page flows
      - Global navigation links (header/footer/menu)
    """

    def __init__(self, global_threshold: float = 0.6):
        # % of pages where link must appear to be treated as global
        self.global_threshold = global_threshold

    # -Find Global Navigation Links
    def _identify_global_links(self, pages: Dict[str, PageNode]) -> Set[str]:
        link_counts = Counter()

        # count how many pages contain each link
        for page in pages.values():
            for link in set(page.links):
                link_counts[link] += 1

        total_pages = max(len(pages), 1)
        global_links: Set[str] = set()

        # mark links appearing on many pages as global
        for link, count in link_counts.items():
            if (count / total_pages) >= self.global_threshold:
                global_links.add(link)

        return global_links

    # Build Flow Graph
    def build_flows(self, pages: Dict[str, PageNode]) -> Dict[str, Any]:

        if not pages:
            return {"nodes": [], "edges": [], "globals": []}

        global_links = self._identify_global_links(pages)

        # Create nodes
        nodes: Dict[str, FlowNode] = {}
        for url, page in pages.items():
            nodes[url] = FlowNode(
                id=url,
                url=url,
                title=page.title or url
            )

        local_edges: List[FlowEdge] = []
        global_edges: List[FlowEdge] = []

        # Create edges
        for url, page in pages.items():
            for link in page.links:

                # skip if page not crawled
                if link not in nodes:
                    continue

                if link in global_links:
                    global_edges.append(
                        FlowEdge(source=url, target=link, type="global")
                    )
                else:
                    local_edges.append(
                        FlowEdge(source=url, target=link, type="local")
                    )

        # Deduplicate
        def dedup(edges: List[FlowEdge]) -> List[FlowEdge]:
            seen = set()
            result = []
            for e in edges:
                key = (e.source, e.target, e.type)
                if key not in seen:
                    seen.add(key)
                    result.append(e)
            return result

        local_edges = dedup(local_edges)
        global_edges = dedup(global_edges)

        # Return JSON
        return {
            "nodes": [
                {"id": n.id, "url": n.url, "title": n.title}
                for n in nodes.values()
            ],
            "edges": [
                {"source": e.source, "target": e.target, "type": e.type}
                for e in local_edges
            ],
            "globals": [
                {"source": e.source, "target": e.target, "type": e.type}
                for e in global_edges
            ]
        }
