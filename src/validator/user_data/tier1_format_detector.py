import os
from typing import Any


class Tier1FormatDetector:
    """Tier 1: Automated format detection - No LLM required.

    Detects:
    - File extension: .h5ad, .csv, .tsv, .bam, .dcm, .vcf, etc.
    - Basic metadata: shape, column names
    - File size and encoding info
    """

    FORMAT_SIGNATURES = {
        ".h5ad": "anndata",
        ".h5": "h5",
        ".csv": "text",
        ".tsv": "text",
        ".txt": "text",
        ".json": "json",
        ".parquet": "parquet",
        ".bam": "binary",
        ".sam": "text",
        ".vcf": "text",
        ".dcm": "dicom",
        ".nii": "nifti",
        ".nii.gz": "nifti",
        ".bed": "text",
        ".fasta": "text",
        ".fastq": "text",
        ".mtx": "matrix",
        ".loom": "loom",
        ".rds": "rds",
        ".h5mu": "mu_data",
    }

    def detect(self, file_path: str) -> dict[str, Any]:
        """Detect file format and basic metadata.

        Args:
            file_path: Path to the user's data file

        Returns:
            Dictionary with detected format and metadata
        """
        if not os.path.exists(file_path):
            return {
                "detected_format": "unknown",
                "shape": None,
                "sample_columns": None,
                "file_size_bytes": 0,
                "detection_method": "none",
                "error": "File not found",
            }

        file_ext = os.path.splitext(file_path)[1].lower()
        file_size = os.path.getsize(file_path)

        result = {
            "file_path": file_path,
            "file_extension": file_ext,
            "detected_format": self.FORMAT_SIGNATURES.get(file_ext, "unknown"),
            "file_size_bytes": file_size,
            "detection_method": "extension",
        }

        if result["detected_format"] == "anndata":
            result.update(self._detect_h5ad(file_path))
        elif result["detected_format"] == "text":
            result.update(self._detect_text_file(file_path))

        return result

    def _detect_h5ad(self, file_path: str) -> dict[str, Any]:
        """Detect .h5ad file metadata.

        Args:
            file_path: Path to .h5ad file

        Returns:
            Dictionary with h5ad-specific metadata
        """
        try:
            import anndata

            adata = anndata.read_h5ad(file_path)
            return {
                "shape": {"rows": adata.n_obs, "columns": adata.n_vars},
                "obs_columns": list(adata.obs.columns) if adata.obs is not None else [],
                "var_columns": list(adata.var.columns) if adata.var is not None else [],
                "encoding_info": f"anndata version {adata.version}",
            }
        except Exception as e:
            return {
                "shape": None,
                "obs_columns": [],
                "var_columns": [],
                "encoding_info": f"error: {str(e)}",
            }

    def _detect_text_file(self, file_path: str) -> dict[str, Any]:
        """Detect text file (csv/tsv) metadata.

        Args:
            file_path: Path to text file

        Returns:
            Dictionary with text file metadata
        """
        try:
            import pandas as pd

            delimiter = "," if file_path.endswith(".csv") else "\t"
            df = pd.read_csv(file_path, delimiter=delimiter, nrows=5)

            return {
                "shape": {"rows": "unknown", "columns": len(df.columns)},
                "sample_columns": list(df.columns),
                "encoding_info": "text/csv",
            }
        except Exception as e:
            return {
                "shape": None,
                "sample_columns": [],
                "encoding_info": f"error: {str(e)}",
            }

    def detect_from_bytes(self, file_bytes: bytes, filename: str) -> dict[str, Any]:
        """Detect format from file bytes.

        Args:
            file_bytes: File content as bytes
            filename: Original filename

        Returns:
            Dictionary with detected format
        """
        file_ext = os.path.splitext(filename)[1].lower()

        return {
            "file_extension": file_ext,
            "detected_format": self.FORMAT_SIGNATURES.get(file_ext, "unknown"),
            "file_size_bytes": len(file_bytes),
            "detection_method": "content" if not file_ext else "extension",
        }


def detect_format(file_path: str) -> dict[str, Any]:
    """Convenience function for format detection.

    Args:
        file_path: Path to file

    Returns:
        Detection result
    """
    detector = Tier1FormatDetector()
    return detector.detect(file_path)