from typing import Any

from validator.paper.paper_task_extractor import PaperTaskExtractorWrapper
from validator.paper.additional_info_extractor import AdditionalInfoExtractor
from validator.paper.paper_merger import PaperMerger


class UserPaperWorkflowExtractor:
    """Extract workflow from user-uploaded papers.

    Based on config/validator/user_papers.md
    Uses same workflow_extraction.md rules as search results.
    """

    def __init__(self, llm=None):
        """Initialize the extractor.

        Args:
            llm: LLM model for extraction
        """
        self.llm = llm
        self.task_extractor = PaperTaskExtractorWrapper(llm=llm)
        self.additional_extractor = AdditionalInfoExtractor(llm=llm)
        self.merger = PaperMerger()

    def extract(
        self,
        paper_text: str,
        filename: str = "user_uploaded",
    ) -> dict[str, Any]:
        """Extract complete workflow from user paper.

        Args:
            paper_text: Full text of the paper
            filename: Original filename

        Returns:
            Complete extracted workflow
        """
        metadata = {
            "pmid": None,
            "year": None,
            "title": filename,
            "authors": [],
            "journal": "user_uploaded",
            "doi": None,
        }

        original_output = self.task_extractor.extract(paper_text)
        additional_output = self.additional_extractor.extract(paper_text, metadata)

        merged = self.merger.merge(original_output, additional_output)
        merged["filename"] = filename
        merged["source"] = "user_uploaded"

        return merged

    def extract_batch(
        self,
        papers: list[tuple[str, str]],
    ) -> list[dict[str, Any]]:
        """Extract workflows from multiple user papers.

        Args:
            papers: List of (filename, paper_text) tuples

        Returns:
            List of extracted workflows
        """
        results = []
        for filename, text in papers:
            result = self.extract(text, filename)
            results.append(result)

        return results


def extract_user_paper(paper_text: str, filename: str = "user_uploaded") -> dict[str, Any]:
    """Convenience function."""
    extractor = UserPaperWorkflowExtractor()
    return extractor.extract(paper_text, filename)