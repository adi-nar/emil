"""Layer 0 - User Papers Loader
Loads user-provided PDF papers and converts them to context.
"""

import os
from typing import List, Optional, Dict, Any

try:
    import PyPDF2
except ImportError:
    PyPDF2 = None


class UserPapersLoader:
    """Load and process user-provided research papers (PDFs)."""

    def __init__(self):
        self.max_text_length = 200000

    def load_papers(self, paper_paths: Optional[List[str]]) -> List[Dict[str, Any]]:
        """Load user-provided papers.

        Args:
            paper_paths: List of paths to PDF files

        Returns:
            List of processed paper contexts
        """
        if not paper_paths:
            return []

        processed_papers = []

        for path in paper_paths:
            if not os.path.exists(path):
                processed_papers.append({
                    "path": path,
                    "success": False,
                    "error": "File not found"
                })
                continue

            paper_context = self._load_single_paper(path)
            processed_papers.append(paper_context)

        return processed_papers

    def _load_single_paper(self, file_path: str) -> Dict[str, Any]:
        """Load a single PDF paper.

        Args:
            file_path: Path to PDF file

        Returns:
            Processed paper context
        """
        if not PyPDF2:
            return {
                "path": file_path,
                "success": False,
                "error": "PyPDF2 not installed",
                "text": ""
            }

        try:
            with open(file_path, "rb") as f:
                pdf_reader = PyPDF2.PdfReader(f)

                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n\n"

                truncated_text = self._truncate_text(text)

                return {
                    "path": file_path,
                    "filename": os.path.basename(file_path),
                    "success": True,
                    "text": truncated_text,
                    "num_pages": len(pdf_reader.pages),
                    "text_length": len(truncated_text)
                }

        except Exception as e:
            return {
                "path": file_path,
                "success": False,
                "error": str(e),
                "text": ""
            }

    def _truncate_text(self, text: str) -> str:
        """Truncate text to max length while preserving complete sentences."""
        if len(text) <= self.max_text_length:
            return text

        truncated = text[:self.max_text_length]
        last_period = truncated.rfind(".")
        last_question = truncated.rfind("?")
        last_exclamation = truncated.rfind("!")

        last_boundary = max(last_period, last_question, last_exclamation)

        if last_boundary > 0:
            return text[:last_boundary + 1]
        else:
            return truncated

    def extract_metadata(self, paper_context: Dict[str, Any]) -> Dict[str, Any]:
        """Extract basic metadata from paper context.

        Args:
            paper_context: Processed paper context

        Returns:
            Metadata dictionary
        """
        return {
            "filename": paper_context.get("filename", ""),
            "num_pages": paper_context.get("num_pages", 0),
            "text_length": paper_context.get("text_length", 0),
            "has_text": len(paper_context.get("text", "")) > 0
        }


def load_user_papers(paper_paths: Optional[List[str]]) -> List[Dict[str, Any]]:
    """Convenience function to load user papers."""
    loader = UserPapersLoader()
    return loader.load_papers(paper_paths)