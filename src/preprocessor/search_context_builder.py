"""Layer 0 - Search Context Builder
Combines prompt + data information + raw_input to create search context for Layer 1.
"""

from typing import Optional, Any

from ..models import SearchContext, DataInfo


class SearchContextBuilder:
    """Build search context from prompt, data info, and raw input."""

    def build(
        self,
        query: str,
        raw_input: str,
        data_info: Optional[DataInfo] = None,
        user_papers_paths: Optional[list] = None
    ) -> SearchContext:
        """Build search context for Layer 1.

        Args:
            query: User's original question/prompt
            raw_input: Raw input from ChromaDB+GPT pipeline
            data_info: Information about user's data (if provided)
            user_papers_paths: Paths to user-uploaded papers (if any)

        Returns:
            SearchContext object with combined context
        """
        has_user_data = data_info is not None
        has_user_papers = user_papers_paths is not None and len(user_papers_paths) > 0

        data_context = None
        if data_info:
            data_context = {
                "domain": data_info.detected_domain,
                "format": data_info.detected_format,
                "score": data_info.domain_score,
                "tools": data_info.matched_tools,
                "shape": data_info.shape,
                "columns": data_info.sample_columns
            }

        prompt_context = self._build_prompt_context(query, data_context)

        return SearchContext(
            prompt_context=prompt_context,
            data_context=data_context,
            raw_input_context=raw_input,
            has_user_data=has_user_data,
            has_user_papers=has_user_papers
        )

    def _build_prompt_context(self, query: str, data_context: Optional[dict]) -> str:
        """Build enhanced prompt context including data information."""
        context_parts = [query]

        if data_context:
            domain = data_context.get("domain")
            format_type = data_context.get("format")

            if domain:
                context_parts.append(f"Domain: {domain}")

            if format_type:
                context_parts.append(f"Data format: {format_type}")

            shape = data_context.get("shape")
            if shape:
                context_parts.append(f"Data shape: {shape}")

        return " | ".join(context_parts)

    def build_search_query(self, search_context: SearchContext, claim_text: str = "") -> str:
        """Build search query combining context and optional claim text.

        Args:
            search_context: The search context
            claim_text: Optional claim text to include

        Returns:
            Enhanced search query string
        """
        query_parts = []

        if claim_text:
            query_parts.append(claim_text)

        if search_context.prompt_context:
            query_parts.append(search_context.prompt_context)

        if search_context.data_context:
            domain = search_context.data_context.get("domain")
            if domain:
                query_parts.append(domain)

        return " ".join(query_parts) if query_parts else search_context.prompt_context


def build_search_context(
    query: str,
    raw_input: str,
    data_info: Optional[DataInfo] = None,
    user_papers_paths: Optional[list] = None
) -> SearchContext:
    """Convenience function to build search context."""
    builder = SearchContextBuilder()
    return builder.build(query, raw_input, data_info, user_papers_paths)