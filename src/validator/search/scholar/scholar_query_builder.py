from typing import Any


class ScholarQueryBuilder:
    """Build Google Scholar search queries.

    Based on config/validator/search_scholar.md
    """

    def build_query(
        self,
        claim: dict[str, Any],
        user_data_context: dict[str, Any],
    ) -> str:
        """Build a Scholar query for a claim.

        Args:
            claim: Claim from Layer 0
            user_data_context: User data context

        Returns:
            Scholar query string
        """
        claim_type = claim.get("claim_type", "")
        claim_text = claim.get("text", "")
        entities = claim.get("entities", {})

        if claim_type == "method_param":
            methods = entities.get("methods", [])
            if methods:
                return f"{methods[0]} batch correction single cell"
            return f"{claim_text} single cell"

        elif claim_type == "finding":
            return claim_text

        elif claim_type == "comparison":
            return f"{claim_text} comparison"

        elif claim_type == "protocol_step":
            return f"{claim_text} pipeline analysis"

        return claim_text


def build_scholar_query(claim: dict[str, Any], user_data_context: dict[str, Any]) -> str:
    """Convenience function."""
    builder = ScholarQueryBuilder()
    return builder.build_query(claim, user_data_context)