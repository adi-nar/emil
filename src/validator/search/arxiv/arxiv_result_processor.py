from typing import Any


class ArxivResultProcessor:
    """Process results from arXiv search.

    Based on config/validator/search_arxiv.md
    """

    def process(
        self,
        raw_result: str,
        claim: dict[str, Any],
    ) -> dict[str, Any]:
        """Process arXiv search results.

        Args:
            raw_result: Raw result from query_arxiv
            claim: Original claim

        Returns:
            Processed results with papers
        """
        if not raw_result or "No papers found" in raw_result:
            return {
                "method": "arxiv",
                "papers": [],
                "status": "no_results",
                "query": claim.get("text", ""),
            }

        papers = []

        blocks = raw_result.split("\n\n")
        for block in blocks:
            if not block.strip():
                continue

            paper = self._parse_paper(block)
            if paper:
                papers.append(paper)

        return {
            "method": "arxiv",
            "papers": papers,
            "total_found": len(papers),
            "query": claim.get("text", ""),
        }

    def _parse_paper(self, block: str) -> dict[str, Any] | None:
        """Parse a single arXiv paper block.

        Args:
            block: Paper block text

        Returns:
            Paper dictionary or None
        """
        title = ""
        summary = ""

        lines = block.strip().split("\n")
        for line in lines:
            line = line.strip()
            if line.startswith("Title:"):
                title = line.split(":", 1)[1].strip()
            elif line.startswith("Summary:"):
                summary = line.split(":", 1)[1].strip()

        if not title:
            return None

        return {
            "title": title,
            "summary": summary,
            "likely_published": False,
            "published_journal": None,
            "relevance": "medium",
            "used_for_workflow": False,
        }


def process_arxiv_results(raw_result: str, claim: dict[str, Any]) -> dict[str, Any]:
    """Convenience function."""
    processor = ArxivResultProcessor()
    return processor.process(raw_result, claim)