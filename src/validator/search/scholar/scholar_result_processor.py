from typing import Any


class ScholarResultProcessor:
    """Process results from Google Scholar search.

    Based on config/validator/search_scholar.md
    """

    def process(
        self,
        raw_result: str,
        claim: dict[str, Any],
    ) -> dict[str, Any]:
        """Process Scholar search results.

        Args:
            raw_result: Raw result from query_scholar
            claim: Original claim

        Returns:
            Processed results with paper
        """
        if not raw_result or "No results found" in raw_result:
            return {
                "method": "scholar",
                "papers": [],
                "status": "no_results",
                "query": claim.get("text", ""),
            }

        paper = self._parse_paper(raw_result)

        return {
            "method": "scholar",
            "papers": [paper] if paper else [],
            "total_found": 1 if paper else 0,
            "query": claim.get("text", ""),
        }

    def _parse_paper(self, raw_result: str) -> dict[str, Any] | None:
        """Parse a single Scholar result.

        Args:
            raw_result: Raw result string

        Returns:
            Paper dictionary or None
        """
        title = ""
        year = None
        venue = ""
        abstract = None

        lines = raw_result.strip().split("\n")
        for line in lines:
            line = line.strip()
            if line.startswith("Title:"):
                title = line.split(":", 1)[1].strip()
            elif line.startswith("Year:"):
                try:
                    year = int(line.split(":", 1)[1].strip())
                except (ValueError, IndexError):
                    pass
            elif line.startswith("Venue:"):
                venue = line.split(":", 1)[1].strip()
            elif line.startswith("Abstract:"):
                abstract = line.split(":", 1)[1].strip()

        if not title:
            return None

        return {
            "title": title,
            "year": year,
            "venue": venue,
            "abstract": abstract,
            "relevance": "medium",
            "used_for_workflow": False,
        }


def process_scholar_results(raw_result: str, claim: dict[str, Any]) -> dict[str, Any]:
    """Convenience function."""
    processor = ScholarResultProcessor()
    return processor.process(raw_result, claim)