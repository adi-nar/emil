from typing import Any


class GroundingQueryBuilder:
    """Build search queries for Gemini Grounding search.

    Based on config/validator/search_grounding.md
    """

    def build_query(
        self,
        claim: dict[str, Any],
        user_data_context: dict[str, Any],
    ) -> str:
        """Build a grounding search query for a claim.

        Args:
            claim: Claim from Layer 0
            user_data_context: User data inspection result

        Returns:
            Search query string
        """
        claim_type = claim.get("claim_type", "")
        claim_text = claim.get("text", "")
        entities = claim.get("entities", {})

        detected_domain = user_data_context.get("user_data_context", {}).get(
            "summary", {}
        ).get("domain", "")

        if claim_type == "method_param":
            return self._build_method_param_query(claim_text, entities, detected_domain)
        elif claim_type == "finding":
            return self._build_finding_query(claim_text, entities, detected_domain)
        elif claim_type == "comparison":
            return self._build_comparison_query(claim_text, entities, detected_domain)
        elif claim_type == "protocol_step":
            return self._build_protocol_step_query(claim_text, entities, detected_domain)
        else:
            return f"{claim_text} {detected_domain} 2023 2024"

    def _build_method_param_query(
        self,
        claim_text: str,
        entities: dict[str, Any],
        domain: str,
    ) -> str:
        """Build query for method_param claims.

        Example: "BBKNN batch correction n_pcs parameter single-cell RNA-seq 2023 2024"
        """
        methods = entities.get("methods", [])

        query_parts = []
        if methods:
            query_parts.append(" ".join(methods))
        else:
            query_parts.append(claim_text)

        if domain:
            query_parts.append(domain)

        query_parts.append("2023 2024")

        return " ".join(query_parts)

    def _build_finding_query(
        self,
        claim_text: str,
        entities: dict[str, Any],
        domain: str,
    ) -> str:
        """Build query for finding claims.

        Example: "single-cell analysis lupus B cell clusters 2023 2024"
        """
        query_parts = [claim_text]

        key_entities = []
        for category in ["cell_types", "diseases", "genes"]:
            key_entities.extend(entities.get(category, []))

        if key_entities:
            query_parts.extend(key_entities[:3])

        if domain:
            query_parts.append(domain)

        query_parts.append("2023 2024")

        return " ".join(query_parts)

    def _build_comparison_query(
        self,
        claim_text: str,
        entities: dict[str, Any],
        domain: str,
    ) -> str:
        """Build query for comparison claims.

        Example: "BBKNN vs Harmony batch correction single-cell 2023 2024"
        """
        query_parts = [claim_text]

        if domain:
            query_parts.append(domain)

        query_parts.append("comparison")
        query_parts.append("2023 2024")

        return " ".join(query_parts)

    def _build_protocol_step_query(
        self,
        claim_text: str,
        entities: dict[str, Any],
        domain: str,
    ) -> str:
        """Build query for protocol_step claims.

        Example: "single-cell RNA-seq analysis pipeline QC normalization clustering 2024"
        """
        query_parts = [claim_text]

        if domain:
            query_parts.append(domain)

        query_parts.append("pipeline")
        query_parts.append("2024")

        return " ".join(query_parts)


def build_grounding_query(
    claim: dict[str, Any],
    user_data_context: dict[str, Any],
) -> str:
    """Convenience function to build grounding query.

    Args:
        claim: Claim from Layer 0
        user_data_context: User data context

    Returns:
        Search query string
    """
    builder = GroundingQueryBuilder()
    return builder.build_query(claim, user_data_context)