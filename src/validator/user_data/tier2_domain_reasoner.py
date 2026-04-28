import json
from typing import Any


class Tier2DomainReasoner:
    """Tier 2: LLM reasoning to identify candidate Biomni domains.

    Based on config/validator/user_data_inspection.md
    Uses the CURRENT layer's LLM - no extra API call needed.
    """

    VALID_DOMAINS = [
        "genomics",
        "immunology",
        "pharmacology",
        "biochemistry",
        "cell_biology",
        "cancer_biology",
        "microbiology",
        "molecular_biology",
        "systems_biology",
        "bioimaging",
        "biophysics",
        "pathology",
        "physiology",
        "bioengineering",
        "synthetic_biology",
    ]

    def __init__(self, llm=None):
        """Initialize the domain reasoner.

        Args:
            llm: LLM model to use (will use the layer's LLM)
        """
        self.llm = llm

    def reason(
        self,
        tier1_output: dict[str, Any],
    ) -> dict[str, Any]:
        """Determine candidate domains based on Tier 1 output.

        Args:
            tier1_output: Output from Tier 1 format detector

        Returns:
            Dictionary with candidate domains and reasoning
        """
        format_info = self._format_tier1_for_prompt(tier1_output)

        prompt = f"""Based on the following detected data characteristics, what are the 2-3 most likely Biomni domains this data could belong to?

Consider:
- What type of analysis would this data support?
- What tools in tool_description/ would work with this format?
- What domain does this data structure typically correspond to?

DATA CHARACTERISTICS:
{format_info}

Available domains: {', '.join(self.VALID_DOMAINS)}

Return a JSON object with:
{{
    "candidate_domains": ["domain1", "domain2"],
    "reasoning": "why these domains",
    "confidence": 0.0-1.0,
    "alternative_interpretations": ["other possible domains"]
}}"""

        message = self.llm.invoke(prompt)

        try:
            result = json.loads(message.content)
        except json.JSONDecodeError:
            result = {
                "candidate_domains": [],
                "reasoning": "Failed to parse LLM response",
                "confidence": 0.0,
                "alternative_interpretations": [],
            }

        return {
            "tier": 2,
            "candidate_domains": result.get("candidate_domains", []),
            "reasoning": result.get("reasoning", ""),
            "confidence": result.get("confidence", 0.5),
            "alternative_interpretations": result.get("alternative_interpretations", []),
        }

    def _format_tier1_for_prompt(self, tier1_output: dict[str, Any]) -> str:
        """Format Tier 1 output for the prompt.

        Args:
            tier1_output: Raw Tier 1 output

        Returns:
            Formatted string for prompt
        """
        lines = [
            f"Format: {tier1_output.get('detected_format', 'unknown')}",
            f"File extension: {tier1_output.get('file_extension', 'unknown')}",
        ]

        if tier1_output.get("shape"):
            lines.append(f"Shape: {tier1_output['shape']}")

        if tier1_output.get("sample_columns"):
            lines.append(f"Columns: {tier1_output['sample_columns']}")

        if tier1_output.get("obs_columns"):
            lines.append(f"Observations (obs) columns: {tier1_output['obs_columns']}")

        if tier1_output.get("var_columns"):
            lines.append(f"Variables (var) columns: {tier1_output['var_columns']}")

        return "\n".join(lines)

    def infer_domain_from_format(self, detected_format: str) -> list[str]:
        """Quick inference of domains based on format (no LLM).

        Args:
            detected_format: Format from Tier 1

        Returns:
            List of likely domains
        """
        format_to_domains = {
            "anndata": ["genomics", "cell_biology", "immunology"],
            "loom": ["genomics", "cell_biology", "immunology"],
            "mu_data": ["genomics", "cell_biology"],
            "csv": ["genomics", "bioinformatics", "general"],
            "tsv": ["genomics", "bioinformatics", "general"],
            "json": ["systems_biology", "bioinformatics"],
            "parquet": ["genomics", "bioinformatics"],
            "text": ["genomics", "bioinformatics", "general"],
            "binary": ["bioimaging", "systems_biology"],
            "dicom": ["bioimaging", "pathology", "medical_imaging"],
            "nifti": ["bioimaging", "neuroimaging", "systems_biology"],
            "bam": ["genomics", "sequence_analysis"],
            "sam": ["genomics", "sequence_analysis"],
            "vcf": ["genomics", "genetics"],
            "bed": ["genomics", "bioinformatics"],
            "fasta": ["genomics", "molecular_biology"],
            "fastq": ["genomics", "sequence_analysis"],
            "matrix": ["genomics", "bioinformatics"],
        }

        return format_to_domains.get(detected_format, ["general"])


def infer_domains(tier1_output: dict[str, Any]) -> dict[str, Any]:
    """Convenience function for domain reasoning.

    Args:
        tier1_output: Tier 1 detection result

    Returns:
        Domain reasoning result
    """
    reasoner = Tier2DomainReasoner()
    return reasoner.reason(tier1_output)