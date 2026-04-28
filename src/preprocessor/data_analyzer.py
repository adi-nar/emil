"""Layer 0 - Data Analyzer
Analyzes user's uploaded data to extract domain, format, and content information.
"""

import os
from typing import Any, Optional

from ..models import DataInfo


class DataAnalyzer:
    """Analyze user's data file to extract domain, format, and content information."""

    FORMAT_SIGNATURES = {
        ".h5ad": "anndata",
        ".h5": "h5",
        ".csv": "csv",
        ".tsv": "tsv",
        ".txt": "text",
        ".json": "json",
        ".parquet": "parquet",
        ".bam": "bam",
        ".sam": "sam",
        ".vcf": "vcf",
        ".dcm": "dicom",
        ".nii": "nifti",
        ".nii.gz": "nifti",
        ".bed": "bed",
        ".fasta": "fasta",
        ".fastq": "fastq",
        ".mtx": "matrix",
        ".loom": "loom",
        ".rds": "rds",
        ".h5mu": "mu_data",
    }

    FORMAT_TO_DOMAIN = {
        "anndata": ["genomics", "cell_biology", "immunology"],
        "h5": ["genomics", "bioinformatics"],
        "csv": ["genomics", "bioinformatics", "general"],
        "tsv": ["genomics", "bioinformatics", "general"],
        "text": ["general", "bioinformatics"],
        "json": ["bioinformatics", "systems_biology"],
        "parquet": ["genomics", "bioinformatics"],
        "bam": ["genomics", "sequence_analysis"],
        "sam": ["genomics", "sequence_analysis"],
        "vcf": ["genomics", "genetics"],
        "dicom": ["bioimaging", "medical_imaging"],
        "nifti": ["bioimaging", "neuroimaging"],
        "bed": ["genomics", "bioinformatics"],
        "fasta": ["genomics", "molecular_biology"],
        "fastq": ["genomics", "sequence_analysis"],
        "matrix": ["genomics", "bioinformatics"],
        "loom": ["genomics", "cell_biology"],
        "rds": ["genomics", "bioinformatics"],
        "mu_data": ["genomics", "cell_biology"],
    }

    def analyze(self, file_path: Optional[str]) -> Optional[DataInfo]:
        """Analyze user's data file.

        Args:
            file_path: Path to user's data file

        Returns:
            DataInfo object with detected information, or None if no file provided
        """
        if not file_path:
            return None

        if not os.path.exists(file_path):
            return DataInfo(
                detected_domain=None,
                detected_format="unknown",
                domain_score=0.0,
                matched_tools=[],
                error="File not found"
            )

        file_ext = os.path.splitext(file_path)[1].lower()
        detected_format = self.FORMAT_SIGNATURES.get(file_ext, "unknown")

        candidate_domains = self.FORMAT_TO_DOMAIN.get(detected_format, ["general"])

        shape = None
        sample_columns = []
        matched_tools = []

        if detected_format == "anndata":
            shape, sample_columns = self._analyze_h5ad(file_path)
            matched_tools = self._get_compatible_tools("anndata")
        elif detected_format == "loom":
            shape, sample_columns = self._analyze_loom(file_path)
            matched_tools = self._get_compatible_tools("loom")
        elif detected_format == "mu_data":
            shape, sample_columns = self._analyze_mu_data(file_path)
            matched_tools = self._get_compatible_tools("mu_data")
        elif detected_format in ["csv", "tsv", "text", "json", "parquet"]:
            shape, sample_columns = self._analyze_text_file(file_path, detected_format)
            matched_tools = self._get_compatible_tools(detected_format)
        elif detected_format in ["bam", "sam", "vcf", "fasta", "fastq"]:
            shape = None
            sample_columns = []
            matched_tools = self._get_compatible_tools(detected_format)
        elif detected_format == "matrix":
            shape, sample_columns = self._analyze_matrix(file_path)
            matched_tools = self._get_compatible_tools("matrix")
        else:
            matched_tools = []

        domain_score = 0.8 if detected_format != "unknown" else 0.0

        return DataInfo(
            detected_domain=candidate_domains[0] if candidate_domains else None,
            detected_format=detected_format,
            domain_score=domain_score,
            matched_tools=matched_tools,
            shape=shape,
            sample_columns=sample_columns
        )

    def _analyze_h5ad(self, file_path: str) -> tuple[Optional[dict], list]:
        """Analyze .h5ad file."""
        try:
            import anndata
            adata = anndata.read_h5ad(file_path)
            shape = {"rows": adata.n_obs, "columns": adata.n_vars}
            obs_cols = list(adata.obs.columns) if adata.obs is not None else []
            return shape, obs_cols
        except Exception as e:
            return None, []

    def _analyze_text_file(self, file_path: str, format_type: str) -> tuple[Optional[dict], list]:
        """Analyze CSV/TSV file."""
        try:
            import pandas as pd
            delimiter = "," if format_type == "csv" else "\t"
            df = pd.read_csv(file_path, delimiter=delimiter, nrows=5)
            shape = {"rows": "unknown", "columns": len(df.columns)}
            return shape, list(df.columns)
        except Exception as e:
            return None, []

    def _get_compatible_tools(self, format_type: str) -> list[str]:
        """Get list of tools compatible with the format."""
        tool_map = {
            "anndata": [
                "annotate_celltype_scRNA",
                "create_scvi_embeddings_scRNA",
                "run_pca",
                "run_umap",
                "find_markers",
                "batch_correct_bbknn",
                "batch_correct_harmony"
            ],
            "loom": [
                "annotate_celltype_scRNA",
                "create_scvi_embeddings_scRNA",
                "run_pca",
                "run_umap",
                "find_markers",
            ],
            "mu_data": [
                "annotate_celltype_scRNA",
                "create_scvi_embeddings_scRNA",
                "run_pca",
                "run_umap",
            ],
            "csv": [
                "load_csv",
                "basic_statistics",
                "filter_genes",
                "normalize_data",
                "merge_datasets"
            ],
            "tsv": [
                "load_csv",
                "basic_statistics",
                "filter_genes",
                "normalize_data"
            ],
            "json": [
                "load_json",
                "basic_statistics",
                "convert_format"
            ],
            "parquet": [
                "load_parquet",
                "basic_statistics",
                "convert_format"
            ],
            "bam": [
                "align_sequences",
                "count_reads",
                "filter_alignments"
            ],
            "vcf": [
                "filter_variants",
                "annotate_variants",
                "variant_quality"
            ],
            "fasta": [
                "align_sequences",
                "translate_dna",
                "find_motifs"
            ],
            "fastq": [
                "quality_control",
                "trim_reads",
                "align_sequences"
            ],
            "matrix": [
                "load_sparse_matrix",
                "normalize_data",
                "run_pca"
            ],
            "text": [
                "load_text",
                "basic_statistics"
            ],
        }
        return tool_map.get(format_type, [])

    def _analyze_loom(self, file_path: str) -> tuple[Optional[dict], list]:
        """Analyze .loom file."""
        try:
            import loompy
            with loompy.connect(file_path) as ds:
                shape = {"rows": ds.shape[0], "columns": ds.shape[1]}
                obs_cols = list(ds.ca.keys()) if ds.ca.keys() else []
                return shape, obs_cols
        except Exception as e:
            return None, []

    def _analyze_mu_data(self, file_path: str) -> tuple[Optional[dict], list]:
        """Analyze .h5mu (muData) file."""
        try:
            import scanpy as sp
            adata = sp.read_h5mu(file_path)
            shape = {"rows": adata.n_obs, "columns": adata.n_vars}
            obs_cols = list(adata.obs.columns) if adata.obs is not None else []
            return shape, obs_cols
        except Exception as e:
            return None, []

    def _analyze_matrix(self, file_path: str) -> tuple[Optional[dict], list]:
        """Analyze matrix market format files."""
        try:
            import scipy.io
            import os
            dir_path = os.path.dirname(file_path)
            matrix_file = os.path.join(dir_path, "matrix.mtx")
            if os.path.exists(matrix_file):
                matrix = scipy.io.mmread(matrix_file)
                shape = {"rows": matrix.shape[0], "columns": matrix.shape[1]}
                return shape, []
            return None, []
        except Exception as e:
            return None, []


def analyze_user_data(file_path: Optional[str]) -> Optional[DataInfo]:
    """Convenience function to analyze user data."""
    analyzer = DataAnalyzer()
    return analyzer.analyze(file_path)