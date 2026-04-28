import json
import re
from typing import Any


class GroundingResultProcessor:
    """Process results from Gemini Grounding search.

    Based on config/validator/search_grounding.md
    """

    def process(
        self,
        raw_result: str | dict,
        claim: dict[str, Any],
    ) -> dict[str, Any]:
        """Process grounding search results.

        Args:
            raw_result: Raw result from grounding search
            claim: Original claim

        Returns:
            Processed results with papers
        """
        if isinstance(raw_result, str):
            return self._process_string_result(raw_result, claim)
        elif isinstance(raw_result, dict):
            return self._process_dict_result(raw_result, claim)
        else:
            return {
                "method": "grounding",
                "papers": [],
                "status": "no_results",
            }

    def _process_string_result(
        self,
        raw_result: str,
        claim: dict[str, Any],
    ) -> dict[str, Any]:
        """Process string result from grounding search.

        Args:
            raw_result: String result
            claim: Original claim

        Returns:
            Processed papers
        """
        papers = []

        lines = raw_result.split("\n")
        current_paper = {}

        for line in lines:
            line = line.strip()
            if not line:
                continue

            if line.startswith("Title:") or line.startswith("Paper:"):
                if current_paper:
                    papers.append(current_paper)
                current_paper = {"title": line.split(":", 1)[1].strip()}

            elif line.startswith("Year:") or line.startswith("Publication"):
                if "title" in current_paper:
                    current_paper["year"] = self._extract_year(line)

            elif line.startswith("URL:") or line.startswith("Link:"):
                if "title" in current_paper:
                    current_paper["url"] = line.split(":", 1)[1].strip()

            elif line.startswith("Summary:") or line.startswith("Abstract:"):
                if "title" in current_paper:
                    current_paper["summary"] = line.split(":", 1)[1].strip()

        if current_paper and "title" in current_paper:
            papers.append(current_paper)

        return {
            "method": "grounding",
            "papers": papers,
            "total_found": len(papers),
            "query": claim.get("text", ""),
        }

    def _process_dict_result(
        self,
        raw_result: dict,
        claim: dict[str, Any],
    ) -> dict[str, Any]:
        """Process dict result from grounding search.

        Args:
            raw_result: Dict result
            claim: Original claim

        Returns:
            Processed papers
        """
        papers = []

        results = raw_result.get("results", raw_result.get("papers", []))
        if isinstance(results, list):
            for item in results:
                paper = {
                    "title": item.get("title", ""),
                    "year": item.get("year"),
                    "url": item.get("url", item.get("link")),
                    "summary": item.get("summary", item.get("description", "")),
                    "relevance": item.get("relevance", "medium"),
                }
                papers.append(paper)

        return {
            "method": "grounding",
            "papers": papers,
            "total_found": len(papers),
            "query": claim.get("text", ""),
        }

    def _extract_year(self, line: str) -> int | None:
        """Extract year from a line.

        Args:
            line: Line containing year

        Returns:
            Year as int or None
        """
        match = re.search(r"\b(20\d{2}|19\d{2})\b", line)
        if match:
            return int(match.group(1))
        return None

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
            "year": paper.get("year"),
            "url": paper.get("url"),
            "summary": paper.get("summary", ""),
            "methodology": None,
            "parameters": {},
            "tools_used": [],
            "relevance": paper.get("relevance", "medium"),
            "used_for_workflow": False,
        }


def process_grounding_results(
    raw_result: str | dict,
    claim: dict[str, Any],
) -> dict[str, Any]:
    """Convenience function to process grounding results.

    Args:
        raw_result: Raw result from grounding search
        claim: Original claim

    Returns:
        Processed results
    """
    processor = GroundingResultProcessor()
    return processor.process(raw_result, claim)