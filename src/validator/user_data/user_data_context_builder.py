from typing import Any

from .tier1_format_detector import Tier1FormatDetector
from .tier2_domain_reasoner import Tier2DomainReasoner
from .tier3_tool_matcher import Tier3ToolMatcher


class UserDataContextBuilder:
    """Build complete user data context by combining all 3 tiers.

    Based on config/validator/user_data_inspection.md
    """

    def __init__(self, llm=None, tool_registry_path: str | None = None):
        """Initialize the builder.

        Args:
            llm: LLM model for Tier 2
            tool_registry_path: Path to tool registry
        """
        self.tier1 = Tier1FormatDetector()
        self.tier2 = Tier2DomainReasoner(llm)
        self.tier3 = Tier3ToolMatcher(tool_registry_path)

    def build_context(
        self,
        file_path: str | None = None,
        file_bytes: bytes | None = None,
        filename: str | None = None,
        user_specified_domain: str | None = None,
    ) -> dict[str, Any]:
        """Build complete user data context through all 3 tiers.

        Args:
            file_path: Path to user file
            file_bytes: File content as bytes
            filename: Original filename (if using bytes)
            user_specified_domain: Optional user-specified domain

        Returns:
            Complete user data context
        """
        if user_specified_domain:
            return self._build_with_user_domain(user_specified_domain)

        if file_path:
            tier1_result = self.tier1.detect(file_path)
        elif file_bytes and filename:
            tier1_result = self.tier1.detect_from_bytes(file_bytes, filename)
        else:
            return self._build_empty_context()

        tier2_result = self.tier2.reason(tier1_result)

        candidate_domains = tier2_result.get("candidate_domains", [])
        if not candidate_domains:
            candidate_domains = self.tier2.infer_domain_from_format(
                tier1_result.get("detected_format", "")
            )

        tier3_result = self.tier3.match(candidate_domains, tier1_result)

        return self._combine_tiers(tier1_result, tier2_result, tier3_result)

    def _build_with_user_domain(self, domain: str) -> dict[str, Any]:
        """Build context when user specifies domain directly.

        Args:
            domain: User-specified domain

        Returns:
            Context with user's domain as primary
        """
        return {
            "user_data_context": {
                "source": "user_specified",
                "tier1_detection": {
                    "detected_format": "user_specified",
                    "shape": None,
                    "sample_columns": [],
                    "file_size_bytes": 0,
                },
                "tier2_reasoning": {
                    "candidate_domains": [domain],
                    "reasoning": f"User specified domain: {domain}",
                    "confidence": 1.0,
                },
                "tier3_verification": {
                    "detected_domain": domain,
                    "domain_score": 1.0,
                    "matched_tools": [],
                    "alternative_domains": [],
                },
                "summary": {
                    "format": "user_specified",
                    "domain": domain,
                    "confidence": 1.0,
                    "compatible_tools_count": 0,
                    "ready_for_analysis": True,
                },
            }
        }

    def _build_empty_context(self) -> dict[str, Any]:
        """Build empty context when no data provided.

        Returns:
            Empty context
        """
        return {
            "user_data_context": {
                "source": "none",
                "tier1_detection": {
                    "detected_format": None,
                    "shape": None,
                    "sample_columns": [],
                },
                "tier2_reasoning": {
                    "candidate_domains": [],
                    "reasoning": "No data provided",
                    "confidence": 0.0,
                },
                "tier3_verification": {
                    "detected_domain": None,
                    "domain_score": 0.0,
                    "matched_tools": [],
                },
                "summary": {
                    "format": None,
                    "domain": None,
                    "confidence": 0.0,
                    "compatible_tools_count": 0,
                    "ready_for_analysis": False,
                },
            }
        }

    def _combine_tiers(
        self,
        tier1: dict[str, Any],
        tier2: dict[str, Any],
        tier3: dict[str, Any],
    ) -> dict[str, Any]:
        """Combine results from all 3 tiers.

        Args:
            tier1: Tier 1 output
            tier2: Tier 2 output
            tier3: Tier 3 output

        Returns:
            Combined context
        """
        matched_tools_count = len(tier3.get("matched_tools", []))
        detected_domain = tier3.get("detected_domain")
        domain_score = tier3.get("domain_score", 0.0)

        return {
            "user_data_context": {
                "source": "file",
                "tier1_detection": {
                    "detected_format": tier1.get("detected_format"),
                    "shape": tier1.get("shape"),
                    "sample_columns": tier1.get("sample_columns"),
                    "file_size_bytes": tier1.get("file_size_bytes"),
                    "detection_method": tier1.get("detection_method"),
                    "obs_columns": tier1.get("obs_columns", []),
                    "var_columns": tier1.get("var_columns", []),
                },
                "tier2_reasoning": {
                    "candidate_domains": tier2.get("candidate_domains", []),
                    "reasoning": tier2.get("reasoning", ""),
                    "confidence": tier2.get("confidence", 0.0),
                    "alternative_interpretations": tier2.get("alternative_interpretations", []),
                },
                "tier3_verification": {
                    "detected_domain": detected_domain,
                    "domain_score": domain_score,
                    "matched_tools": tier3.get("matched_tools", []),
                    "alternative_domains": tier3.get("alternative_domains", []),
                },
                "summary": {
                    "format": tier1.get("detected_format"),
                    "domain": detected_domain,
                    "subdomain": self._infer_subdomain(tier1, detected_domain),
                    "confidence": domain_score,
                    "compatible_tools_count": matched_tools_count,
                    "ready_for_analysis": matched_tools_count > 0 or domain_score > 0.5,
                },
            }
        }

    def _infer_subdomain(
        self,
        tier1: dict[str, Any],
        domain: str | None,
    ) -> str | None:
        """Infer subdomain from format and domain.

        Args:
            tier1: Tier 1 output
            domain: Detected domain

        Returns:
            Subdomain or None
        """
        if not domain:
            return None

        format_type = tier1.get("detected_format", "")

        if domain == "genomics" and format_type == "anndata":
            return "scRNA-seq"

        if domain == "bioimaging":
            if tier1.get("file_extension") in [".dcm", ".nii"]:
                return "medical_imaging"

        return None


def build_user_data_context(
    file_path: str | None = None,
    user_specified_domain: str | None = None,
) -> dict[str, Any]:
    """Convenience function to build user data context.

    Args:
        file_path: Path to user file
        user_specified_domain: Optional user-specified domain

    Returns:
        Complete user data context
    """
    builder = UserDataContextBuilder()
    return builder.build_context(
        file_path=file_path,
        user_specified_domain=user_specified_domain,
    )