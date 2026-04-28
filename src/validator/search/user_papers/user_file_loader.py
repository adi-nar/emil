import os
from typing import Any


class UserFileLoader:
    """Load user-uploaded paper files.

    Based on config/validator/user_papers.md
    """

    SUPPORTED_FORMATS = {
        ".pdf": "pdf",
        ".txt": "text",
        ".md": "markdown",
    }

    def load_file(self, file_path: str) -> dict[str, Any]:
        """Load a user-provided file.

        Args:
            file_path: Path to the uploaded file

        Returns:
            Dictionary with file content and metadata
        """
        if not os.path.exists(file_path):
            return {
                "success": False,
                "error": "File not found",
            }

        file_ext = os.path.splitext(file_path)[1].lower()
        format_type = self.SUPPORTED_FORMATS.get(file_ext)

        if not format_type:
            return {
                "success": False,
                "error": f"Unsupported file format: {file_ext}",
            }

        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

            return {
                "success": True,
                "format": format_type,
                "filename": os.path.basename(file_path),
                "content": content,
                "file_size": len(content),
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def load_files(self, file_paths: list[str]) -> list[dict[str, Any]]:
        """Load multiple user files.

        Args:
            file_paths: List of file paths

        Returns:
            List of loaded file results
        """
        results = []
        for path in file_paths:
            result = self.load_file(path)
            result["file_path"] = path
            results.append(result)

        return results


def load_user_file(file_path: str) -> dict[str, Any]:
    """Convenience function."""
    loader = UserFileLoader()
    return loader.load_file(file_path)