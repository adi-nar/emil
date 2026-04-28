from typing import Any


class WikiResultProcessor:
    """Process results from wiki lookup.

    Based on config/validator/wiki_lookup.md
    """

    def process(
        self,
        wiki_results: list[dict[str, Any]],
        claim: dict[str, Any],
    ) -> dict[str, Any]:
        """Process wiki search results.

        Args:
            wiki_results: Results from wiki search
            claim: Original claim

        Returns:
            Processed results
        """
        if not wiki_results:
            return {
                "method": "wiki",
                "papers": [],
                "status": "no_results",
                "query": claim.get("text", ""),
            }

        papers = []
        for result in wiki_results:
            papers.append({
                "title": result.get("title", ""),
                "content": result.get("content", ""),
                "relevance": result.get("relevance", "medium"),
                "session_date": result.get("session_date", ""),
            })

        return {
            "method": "wiki",
            "papers": papers,
            "total_found": len(papers),
            "query": claim.get("text", ""),
        }


def process_wiki_results(wiki_results: list, claim: dict[str, Any]) -> dict[str, Any]:
    """Convenience function."""
    processor = WikiResultProcessor()
    return processor.process(wiki_results, claim)