import json
import re
from typing import Any

from langchain_core.prompts import ChatPromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter


class AdditionalInfoExtractor:
    """Extract additional information from papers beyond PaperTaskExtractor.

    This class adds NEW fields to the paper extraction:
    - metadata (pmid, year, title, authors, journal, doi)
    - methodology_type (experimental/computational)
    - methodology_steps (ordered steps)
    - parameters (exact numeric/boolean)
    - tools_used
    - workflow_steps (detailed)
    - dataset_info (n_cells, n_genes, technology, tissue, disease, species, sample_size)
    - findings
    - relevance_to_user_data

    Based on config/validator/workflow_extraction.md
    """

    def __init__(
        self,
        llm=None,
        chunk_size: int = 4000,
        chunk_overlap: int = 400,
    ):
        """Initialize the extractor.

        Args:
            llm: LLM model to use
            chunk_size: Size of text chunks for processing
            chunk_overlap: Overlap between chunks
        """
        self.llm = llm
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self._configure_prompts()

    def _configure_prompts(self):
        """Configure the prompts for extracting additional information."""

        self.metadata_extraction_prompt = """You are a biomedical research metadata extractor.

Extract the following metadata from the paper text provided:
- pmid (PubMed ID if available)
- year (publication year)
- title (paper title)
- authors (list of authors)
- journal (publication journal)
- doi (Digital Object Identifier)

If any field is not available, use null.

PAPER TEXT:
{paper_text}

Return a JSON object with the metadata fields."""

        self.methodology_extraction_prompt = """You are a research methodology expert specializing in extracting detailed workflows from academic papers.

Based on config/validator/workflow_extraction.md, extract the following from this paper:

1. METHODOLOGY: What was the main computational approach used?
2. METHODOLOGY_TYPE: Is this "experimental" or "computational"?
3. METHODOLOGY_STEPS: List the steps in order (e.g., ["QC", "Normalization", "Batch Correction", "Clustering"])
4. PARAMETERS: Extract ALL exact numeric/boolean parameters mentioned (e.g., n_pcs=20, resolution=1.0)
5. TOOLS_USED: List all tools/packages mentioned (e.g., scanpy, bbknn, Seurat)
6. WORKFLOW_STEPS: For each step, extract:
   - Step name
   - Action performed
   - Specific thresholds (exact values)
   - Tool used
   - Tool function (specific function name)
   - Why this approach was used
   - Alternative approaches considered
   - Potential issues
   - Success indicators
   - Failure modes
7. DATASET_INFO: Extract dataset characteristics:
   - n_cells (number of cells)
   - n_genes (number of genes)
   - technology (e.g., 10x Genomics, SMART-seq)
   - tissue
   - disease
   - species
   - sample_size
8. FINDINGS: What were the key findings from this paper?
9. RELEVANCE_TO_USER_DATA: Why does this paper apply to the user's data context?

PAPER TEXT:
{paper_text}

IMPORTANT:
- Only extract EXACT values explicitly stated in the paper
- Do NOT estimate or infer parameters
- Use null for fields not mentioned

Return a JSON object with all these fields."""

        self.consolidation_prompt = """You are a research methodology expert. Consolidate the extracted information from multiple chunks of a paper.

Combine and organize the following extracted information from paper chunks:
{extracted_info}

Ensure:
- All workflow_steps are properly ordered
- Parameters are aggregated (remove duplicates)
- dataset_info is complete
- findings are comprehensive

Return a JSON object with all the fields properly consolidated."""

    def extract(
        self,
        paper_text: str,
        paper_metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Extract additional information from paper text.

        Args:
            paper_text: Full text content of the paper
            paper_metadata: Optional metadata (pmid, title, year, etc.)

        Returns:
            Dictionary containing additional extracted fields
        """
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        chunks = text_splitter.split_text(paper_text)

        extracted_chunks = []
        for chunk in chunks:
            extracted = self._extract_from_chunk(chunk)
            extracted_chunks.append(extracted)

        consolidated = self._consolidate_chunks(extracted_chunks)

        if paper_metadata:
            consolidated["metadata"] = paper_metadata
        else:
            consolidated["metadata"] = self._extract_metadata(paper_text)

        return consolidated

    def _extract_from_chunk(self, chunk_text: str) -> dict[str, Any]:
        """Extract information from a single chunk.

        Args:
            chunk_text: Text chunk to process

        Returns:
            Extracted information from this chunk
        """
        prompt = self.methodology_extraction_prompt.format(paper_text=chunk_text)
        message = self.llm.invoke(prompt)

        try:
            result = json.loads(message.content)
        except json.JSONDecodeError:
            json_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", message.content)
            if json_match:
                result = json.loads(json_match.group(1))
            else:
                result = {}

        return result

    def _consolidate_chunks(self, chunk_results: list[dict[str, Any]]) -> dict[str, Any]:
        """Consolidate extracted information from multiple chunks.

        Args:
            chunk_results: List of extracted results from each chunk

        Returns:
            Consolidated results
        """
        if len(chunk_results) == 1:
            return chunk_results[0]

        combined_info = "\n\n===== CHUNK SEPARATOR =====\n\n".join(
            [json.dumps(r, indent=2) for r in chunk_results]
        )

        prompt = self.consolidation_prompt.format(extracted_info=combined_info)
        message = self.llm.invoke(prompt)

        try:
            result = json.loads(message.content)
        except json.JSONDecodeError:
            json_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", message.content)
            if json_match:
                result = json.loads(json_match.group(1))
            else:
                result = chunk_results[0]

        return result

    def _extract_metadata(self, paper_text: str) -> dict[str, Any]:
        """Extract metadata from paper text.

        Args:
            paper_text: Full paper text

        Returns:
            Metadata dictionary
        """
        prompt = self.metadata_extraction_prompt.format(paper_text=paper_text[:5000])
        message = self.llm.invoke(prompt)

        try:
            result = json.loads(message.content)
        except json.JSONDecodeError:
            json_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", message.content)
            if json_match:
                result = json.loads(json_match.group(1))
            else:
                result = {}

        return {
            "pmid": result.get("pmid"),
            "year": result.get("year"),
            "title": result.get("title"),
            "authors": result.get("authors", []),
            "journal": result.get("journal"),
            "doi": result.get("doi"),
        }


def extract_parameters(text: str) -> dict[str, Any]:
    """Extract exact numeric/boolean parameters from text.

    Args:
        text: Text to extract parameters from

    Returns:
        Dictionary of parameter_name: value
    """
    parameter_patterns = [
        r"(\w+)\s*=\s*(\d+\.?\d*)",
        r"(\w+)\s*=\s*(True|False)",
        r"n_(\w+)\s*=\s*(\d+)",
    ]

    parameters = {}
    for pattern in parameter_patterns:
        matches = re.findall(pattern, text)
        for match in matches:
            if len(match) == 2:
                key, value = match
                if value == "True":
                    parameters[key] = True
                elif value == "False":
                    parameters[key] = False
                else:
                    try:
                        parameters[key] = int(value)
                    except ValueError:
                        try:
                            parameters[key] = float(value)
                        except ValueError:
                            parameters[key] = value

    return parameters