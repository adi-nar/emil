"""Pydantic models for Layer 0 Preprocessor."""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class EntityExtraction(BaseModel):
    """Extracted entities from a claim."""
    genes: List[str] = Field(default_factory=list, description="Gene symbols found in claim")
    cell_types: List[str] = Field(default_factory=list, description="Cell type names")
    methods: List[str] = Field(default_factory=list, description="Computational methods/tools")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Method parameters")
    diseases: List[str] = Field(default_factory=list, description="Disease names")
    compartments: List[str] = Field(default_factory=list, description="Tissue/compartment names")


class Claim(BaseModel):
    """A single extracted claim with metadata."""
    id: int = Field(..., description="Claim ID")
    text: str = Field(..., description="The claim text")
    pmids: List[str] = Field(default_factory=list, description="PMIDs supporting this claim")
    claim_type: str = Field(..., description="method_param | finding | comparison | protocol_step")
    entities: EntityExtraction = Field(default_factory=EntityExtraction)
    initial_confidence: float = Field(0.0, ge=0.0, le=1.0, description="Bayesian prior confidence")


class ResponseSections(BaseModel):
    """Parsed sections from GPT response_text."""
    summary: Optional[str] = Field(None, description="Brief summary section")
    key_findings: List[str] = Field(default_factory=list, description="Key findings as list")
    tables: List[Dict] = Field(default_factory=list, description="Extracted tables")
    conclusion: Optional[str] = Field(None, description="Conclusion section")


class HardwareProfile(BaseModel):
    """Hardware configuration details."""
    gpu_vram_gb: Optional[int] = None
    cuda: bool = False
    max_model_params_b: Optional[int] = None
    preferred_backends: List[str] = Field(default_factory=list)


class HardwareContext(BaseModel):
    """Hardware context for execution."""
    source: str = Field("file", description="file or user_specified")
    profile: HardwareProfile = Field(default_factory=HardwareProfile)


class DataInfo(BaseModel):
    """Information about user's uploaded data."""
    detected_domain: Optional[str] = Field(None, description="Domain detected from data (e.g., genomics, immunology)")
    detected_format: Optional[str] = Field(None, description="Format of data file (e.g., h5ad, csv)")
    domain_score: float = Field(0.0, description="Confidence score for domain detection")
    matched_tools: List[str] = Field(default_factory=list, description="Tools compatible with this data")
    shape: Optional[Dict[str, int]] = Field(None, description="Shape of data (rows, columns)")
    sample_columns: List[str] = Field(default_factory=list, description="Sample column names")
    error: Optional[str] = Field(None, description="Error message if data analysis failed")


class SearchContext(BaseModel):
    """Combined context for searching papers and datasets."""
    prompt_context: str = Field(..., description="Original prompt/question")
    data_context: Optional[Dict[str, Any]] = Field(None, description="Context from user's data (if provided)")
    raw_input_context: str = Field("", description="Raw input from ChromaDB+GPT pipeline")
    has_user_data: bool = Field(False, description="Whether user provided data")
    has_user_papers: bool = Field(False, description="Whether user provided research papers")


class PreprocessorInput(BaseModel):
    """Input to Layer 0 Preprocessor."""
    query: str = Field(..., description="User's original question")
    response_text: str = Field(..., description="GPT synthesis output")
    pmids: List[str] = Field(default_factory=list, description="PMIDs from GPT references")
    images: List[str] = Field(default_factory=list, description="Base64 encoded images")
    raw_input: str = Field("", description="VectorDB context that GPT saw")
    user_data_path: Optional[str] = Field(None, description="Path to user's data file (if provided)")
    user_papers: Optional[List[str]] = Field(default_factory=list, description="Paths to user-uploaded PDF papers")


class PreprocessorOutput(BaseModel):
    """Output from Layer 0 Preprocessor."""
    query: str
    response_sections: ResponseSections
    claims: List[Claim] = Field(default_factory=list)
    images: List[str] = Field(default_factory=list)
    hardware_context: HardwareContext = Field(default_factory=HardwareContext)
    search_context: Optional[SearchContext] = Field(None, description="Combined context for paper search")
    user_data_info: Optional[DataInfo] = Field(None, description="Information about user's data")
    user_papers_loaded: bool = Field(False, description="Whether user papers were loaded")
    user_papers_context: List[Dict[str, Any]] = Field(default_factory=list, description="Processed user paper contexts")