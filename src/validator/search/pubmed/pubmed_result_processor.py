import re
from typing import Any


class PubMedResultProcessor:
    """Process results from PubMed search.

    Based on config/validator/search_pubmed.md
    """

    def process(
        self,
        raw_result: str,
        claim: dict[str, Any],
    ) -> dict[str, Any]:
        """Process PubMed search results.

        Args:
            raw_result: Raw result from query_pubmed
            claim: Original claim

        Returns:
            Processed results with papers
        """
        papers = []

        if not raw_result or "No papers found" in raw_result:
            return {
                "method": "pubmed",
                "papers": [],
                "status": "no_results",
                "query": claim.get("text", ""),
            }

        paper_blocks = raw_result.split("\n\n---\n\n")

        for block in paper_blocks:
            if not block.strip():
                continue

            paper = self._parse_paper_block(block)
            if paper:
                papers.append(paper)

        return {
            "method": "pubmed",
            "papers": papers,
            "total_found": len(papers),
            "query": claim.get("text", ""),
        }

    def _parse_paper_block(self, block: str) -> dict[str, Any] | None:
        """Parse a single paper block.

        Args:
            block: Paper block text

        Returns:
            Paper dictionary or None
        """
        title = ""
        abstract = ""
        journal = ""

        lines = block.strip().split("\n")
        for line in lines:
            line = line.strip()
            if line.startswith("Title:"):
                title = line.split(":", 1)[1].strip()
            elif line.startswith("Abstract:"):
                abstract = line.split(":", 1)[1].strip()
            elif line.startswith("Journal:"):
                journal = line.split(":", 1)[1].strip()

        if not title:
            return None

        return {
            "title": title,
            "abstract": abstract,
            "journal": journal,
            "pmid": None,
            "relevance": self._assess_relevance(title, abstract),
            "used_for_workflow": False,
        }

    def _assess_relevance(
        self,
        title: str,
        abstract: str,
    ) -> str:
        """Assess relevance of a paper.

        Args:
            title: Paper title
            abstract: Paper abstract

        Returns:
            "high", "medium", or "low"
        """
        text = (title + " " + abstract).lower()

        high_indicators = ["batch correction", "integration", "single-cell", "scRNA-seq"]
        medium_indicators = ["analysis", "clustering", "dimensionality"]

        for indicator in high_indicators:
            if indicator in text:
                return "high"

        for indicator in medium_indicators:
            if indicator in text:
                return "medium"

        return "low"

    def extract_paper_details(
        self,
        paper: dict[str, Any],
    ) -> dict[str, Any]:
        """Extract detailed information from a paper.

        Args:
            paper: Paper dict

        Returns:
            Detailed paper info
        """
        return {
            "pmid": paper.get("pmid"),
            "title": paper.get("title", ""),
            "abstract": paper.get("abstract", ""),
            "journal": paper.get("journal", ""),
            "relevance": paper.get("relevance", "medium"),
            "methodology": None,
            "parameters": {},
            "tools_used": [],
        }


def process_pubmed_results(
    raw_result: str,
    claim: dict[str, Any],
) -> dict[str, Any]:
    """Convenience function to process PubMed results.

    Args:
        raw_result: Raw result from query_pubmed
        claim: Original claim

    Returns:
        Processed results
    """
    processor = PubMedResultProcessor()
    return processor.process(raw_result, claim)