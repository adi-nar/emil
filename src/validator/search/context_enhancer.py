"""Layer 1 - Context Query Enhancer
Enhances search queries with domain/format/context from Layer 0 before calling Biomni.
"""

from typing import Any, Optional


class ContextQueryEnhancer:
    """Enhances queries with context from Layer 0 search_context."""

    def build_enhanced_query(
        self,
        claim: dict[str, Any],
        search_context: dict[str, Any],
    ) -> str:
        """Build enhanced query combining claim text with context.

        Args:
            claim: Claim from Layer 0
            search_context: Search context from Layer 0

        Returns:
            Enhanced query string with context metadata
        """
        claim_text = claim.get("text", "")

        data_context = search_context.get("data_context", {})

        if not data_context:
            return claim_text

        domain = data_context.get("domain")
        format_type = data_context.get("format")
        tools = data_context.get("tools", [])
        shape = data_context.get("shape")

        parts = []

        if domain:
            parts.append(f"[Domain: {domain}]")

        if format_type:
            parts.append(f"[Format: {format_type}]")

        if tools and len(tools) <= 2:
            tools_str = ", ".join(tools)
            parts.append(f"[Compatible tools: {tools_str}]")

        if shape:
            rows = shape.get("rows", "unknown")
            cols = shape.get("columns", "unknown")
            if rows != "unknown":
                parts.append(f"[Data shape: {rows} x {cols}]")

        context_prefix = " ".join(parts)

        if context_prefix:
            return f"{context_prefix} {claim_text}".strip()

        return claim_text

    def build_enhanced_prompt(
        self,
        claim: dict[str, Any],
        search_context: dict[str, Any],
    ) -> str:
        """Build enhanced prompt for database functions that use prompt parameter.

        Args:
            claim: Claim from Layer 0
            search_context: Search context from Layer 0

        Returns:
            Enhanced prompt string
        """
        claim_text = claim.get("text", "")
        entities = claim.get("entities", {})
        genes = entities.get("genes", [])
        diseases = entities.get("diseases", [])

        data_context = search_context.get("data_context", {})

        if not data_context:
            if genes:
                return f"Find data related to {genes[0]}"
            return f"Find data related to {claim_text[:150]}"

        domain = data_context.get("domain", "")
        format_type = data_context.get("format", "")

        prompt_parts = []

        if domain:
            prompt_parts.append(f"in the {domain} domain")

        if format_type:
            prompt_parts.append(f"using {format_type} data format")

        if genes:
            prompt_parts.append(f"for gene {genes[0]}")

        if diseases:
            prompt_parts.append(f"associated with {diseases[0]}")

        base = claim_text[:100] if claim_text else "biomedical data"
        context_str = " ".join(prompt_parts)

        return f"Find {context_str} - {base}" if context_str else f"Find data related to {base}"

    def build_pubmed_query(
        self,
        claim: dict[str, Any],
        search_context: dict[str, Any],
    ) -> str:
        """Build PubMed-specific query with context.

        Args:
            claim: Claim from Layer 0
            search_context: Search context from Layer 0

        Returns:
            PubMed-formatted query string
        """
        claim_text = claim.get("text", "")
        entities = claim.get("entities", {})
        claim_type = claim.get("claim_type", "")

        data_context = search_context.get("data_context", {})
        domain = data_context.get("domain") if data_context else None

        query_parts = []

        genes = entities.get("genes", [])
        diseases = entities.get("diseases", [])
        cell_types = entities.get("cell_types", [])

        for item in genes[:2] + diseases[:2] + cell_types[:1]:
            if item:
                query_parts.append(item)

        if not query_parts:
            query_parts.append(claim_text[:50])

        base_query = " AND ".join(query_parts)

        if domain:
            base_query = f"{base_query} AND {domain}"

        return base_query

    def build_geo_query(
        self,
        claim: dict[str, Any],
        search_context: dict[str, Any],
    ) -> str:
        """Build GEO-specific query with context.

        Args:
            claim: Claim from Layer 0
            search_context: Search context from Layer 0

        Returns:
            GEO search term string
        """
        entities = claim.get("entities", {})
        genes = entities.get("genes", [])
        diseases = entities.get("diseases", [])

        data_context = search_context.get("data_context", {})
        domain = data_context.get("domain") if data_context else None

        query_parts = []

        if genes:
            query_parts.append(genes[0])

        if diseases:
            query_parts.append(diseases[0])

        if domain:
            query_parts.append(domain)

        query_parts.append("gse[ETYP]")

        return " AND ".join(query_parts)


def enhance_query(
    claim: dict[str, Any],
    search_context: dict[str, Any],
) -> str:
    """Convenience function to enhance a query."""
    enhancer = ContextQueryEnhancer()
    return enhancer.build_enhanced_query(claim, search_context)


def enhance_prompt(
    claim: dict[str, Any],
    search_context: dict[str, Any],
) -> str:
    """Convenience function to enhance a prompt."""
    enhancer = ContextQueryEnhancer()
    return enhancer.build_enhanced_prompt(claim, search_context)