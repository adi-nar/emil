from typing import Any


class PubMedQueryBuilder:
    """Build PubMed search queries.

    Based on config/validator/search_pubmed.md

    Uses field tags: [tiab] = title/abstract
    Date filters: ("2022/01/01"[PDAT] : "3000/12/31"[PDAT])
    """

    def build_query(
        self,
        claim: dict[str, Any],
        user_data_context: dict[str, Any],
    ) -> str:
        """Build a PubMed query for a claim.

        Args:
            claim: Claim from Layer 0
            user_data_context: User data inspection result

        Returns:
            PubMed query string
        """
        claim_type = claim.get("claim_type", "")
        claim_text = claim.get("text", "")
        entities = claim.get("entities", {})

        if claim_type == "method_param":
            return self._build_method_param_query(claim_text, entities)
        elif claim_type == "finding":
            return self._build_finding_query(claim_text, entities)
        elif claim_type == "comparison":
            return self._build_comparison_query(claim_text, entities)
        elif claim_type == "protocol_step":
            return self._build_protocol_step_query(claim_text, entities)
        else:
            return f"{claim_text}[tiab] AND (2022:2024[PDAT])"

    def _build_method_param_query(
        self,
        claim_text: str,
        entities: dict[str, Any],
    ) -> str:
        """Build query for method_param claims.

        Example: "BBKNN[tiab] AND batch correction[tiab] AND 2022:2024[PDAT]"
        """
        methods = entities.get("methods", [])
        if methods:
            method = methods[0]
            return f"{method}[tiab] AND batch correction[tiab] AND (2022:2024[PDAT])"

        return f"{claim_text}[tiab] AND (2022:2024[PDAT])"

    def _build_finding_query(
        self,
        claim_text: str,
        entities: dict[str, Any],
    ) -> str:
        """Build query for finding claims.

        Example: "lupus[tiab] AND B cell[tiab] AND single-cell[tiab] AND 2022:2024[PDAT]"
        """
        query_parts = []

        for category in ["diseases", "cell_types", "genes"]:
            items = entities.get(category, [])
            if items:
                query_parts.append(f"{items[0]}[tiab]")

        if not query_parts:
            query_parts.append(f"{claim_text}[tiab]")

        query_parts.append("(2022:2024[PDAT])")

        return " AND ".join(query_parts)

    def _build_comparison_query(
        self,
        claim_text: str,
        entities: dict[str, Any],
    ) -> str:
        """Build query for comparison claims.

        Example: "(BBKNN[tiab] OR Harmony[tiab]) AND batch correction[tiab] AND comparison[tiab] AND 2022:2024[PDAT]"
        """
        methods = entities.get("methods", [])

        if len(methods) >= 2:
            method_clause = f"({methods[0]}[tiab] OR {methods[1]}[tiab])"
            return f"{method_clause} AND comparison[tiab] AND (2022:2024[PDAT])"

        return f"{claim_text}[tiab] AND comparison[tiab] AND (2022:2024[PDAT])"

    def _build_protocol_step_query(
        self,
        claim_text: str,
        entities: dict[str, Any],
    ) -> str:
        """Build query for protocol_step claims.

        Example: "batch correction[tiab] AND single-cell[tiab] AND 2022:2024[PDAT]"
        """
        return f"{claim_text}[tiab] AND (2022:2024[PDAT])"


def build_pubmed_query(
    claim: dict[str, Any],
    user_data_context: dict[str, Any],
) -> str:
    """Convenience function to build PubMed query.

    Args:
        claim: Claim from Layer 0
        user_data_context: User data context

    Returns:
        PubMed query string
    """
    builder = PubMedQueryBuilder()
    return builder.build_query(claim, user_data_context)