from typing import Any


class ArxivQueryBuilder:
    """Build arXiv search queries.

    Based on config/validator/search_arxiv.md
    """

    def build_query(
        self,
        claim: dict[str, Any],
        user_data_context: dict[str, Any],
    ) -> str:
        """Build an arXiv query for a claim.

        Args:
            claim: Claim from Layer 0
            user_data_context: User data context

        Returns:
            arXiv query string
        """
        claim_type = claim.get("claim_type", "")
        claim_text = claim.get("text", "")
        entities = claim.get("entities", {})

        if claim_type == "method_param":
            methods = entities.get("methods", [])
            if methods:
                return f"{methods[0]} batch correction single cell"
            return claim_text

        elif claim_type == "finding":
            return claim_text

        elif claim_type == "comparison":
            return f"{claim_text} comparison"

        elif claim_type == "protocol_step":
            return f"{claim_text} analysis pipeline"

        return claim_text


def build_arxiv_query(claim: dict[str, Any], user_data_context: dict[str, Any]) -> str:
    """Convenience function."""
    builder = ArxivQueryBuilder()
    return builder.build_query(claim, user_data_context)