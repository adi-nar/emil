from typing import Any

from biomni.agent.env_collection import PaperTaskExtractor


class PaperTaskExtractorWrapper:
    """Wrapper for Biomni's PaperTaskExtractor to extract generalizable tasks.

    This wrapper uses the original PaperTaskExtractor to extract:
    - tasks: Generalizable computational tasks
    - databases: Commonly used databases
    - software: Software packages/tools mentioned
    """

    def __init__(
        self,
        llm: str = "claude-3-7-sonnet-20250219",
        chunk_size: int = 4000,
        chunk_overlap: int = 400,
    ):
        """Initialize the wrapper.

        Args:
            llm: LLM model to use
            chunk_size: Size of text chunks for processing
            chunk_overlap: Overlap between chunks
        """
        self.llm = llm
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.extractor = PaperTaskExtractor(
            llm=llm,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

    def extract(self, paper_text: str) -> dict[str, list[dict[str, Any]]]:
        """Extract tasks, databases, and software from a paper.

        Args:
            paper_text: Full text content of the paper

        Returns:
            Dictionary containing:
            - tasks: List of task objects
            - databases: List of database objects
            - software: List of software objects
        """
        log, results = self.extractor.go(paper_text)

        return {
            "tasks": results.get("tasks", []),
            "databases": results.get("databases", []),
            "software": results.get("software", []),
        }

    def extract_with_metadata(
        self,
        paper_text: str,
        paper_metadata: dict[str, Any],
    ) -> dict[str, Any]:
        """Extract tasks with paper metadata included.

        Args:
            paper_text: Full text content of the paper
            paper_metadata: Metadata (pmid, title, year, etc.)

        Returns:
            Dictionary containing extracted info + metadata
        """
        extracted = self.extract(paper_text)

        return {
            "metadata": paper_metadata,
            "tasks": extracted["tasks"],
            "databases": extracted["databases"],
            "software": extracted["software"],
        }

    def get_task_names(self, extraction_results: dict[str, list]) -> list[str]:
        """Get a list of task names from extraction results.

        Args:
            extraction_results: Results from extract()

        Returns:
            List of task names
        """
        return [task.get("task_name", "") for task in extraction_results.get("tasks", [])]

    def get_software_names(self, extraction_results: dict[str, list]) -> list[str]:
        """Get a list of software names from extraction results.

        Args:
            extraction_results: Results from extract()

        Returns:
            List of software names
        """
        return [sw.get("name", "") for sw in extraction_results.get("software", [])]