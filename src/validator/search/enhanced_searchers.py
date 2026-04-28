"""Layer 1 - Enhanced Literature Searchers
Wrappers that use ContextQueryEnhancer + call original Biomni functions.
"""

from typing import Any
from ..context_enhancer import ContextQueryEnhancer


class EnhancedPubMedSearcher:
    """PubMed searcher with context-aware query enhancement."""

    def __init__(self):
        self.enhancer = ContextQueryEnhancer()

    def search(
        self,
        claim: dict[str, Any],
        user_data_context: dict[str, Any],
        search_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Search PubMed with context-enhanced query.

        Args:
            claim: Claim from Layer 0
            user_data_context: User data context (unused for literature)
            search_context: Search context from Layer 0

        Returns:
            PubMed search results
        """
        try:
            from biomni.tool.literature import query_pubmed

            enhanced_query = self.enhancer.build_pubmed_query(claim, search_context)

            result = query_pubmed(enhanced_query, max_papers=10)

            return {
                "method": "pubmed",
                "papers": result,
                "enhanced_query": enhanced_query,
                "status": "success" if result else "no_results",
            }
        except Exception as e:
            return {
                "method": "pubmed",
                "papers": [],
                "error": str(e),
                "status": "error",
            }


class EnhancedScholarSearcher:
    """Google Scholar searcher with context-aware query enhancement."""

    def __init__(self):
        self.enhancer = ContextQueryEnhancer()

    def search(
        self,
        claim: dict[str, Any],
        user_data_context: dict[str, Any],
        search_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Search Google Scholar with context-enhanced query.

        Args:
            claim: Claim from Layer 0
            user_data_context: User data context (unused for literature)
            search_context: Search context from Layer 0

        Returns:
            Scholar search results
        """
        try:
            from biomni.tool.literature import query_scholar

            enhanced_query = self.enhancer.build_enhanced_query(claim, search_context)

            result = query_scholar(enhanced_query)

            return {
                "method": "scholar",
                "papers": result,
                "enhanced_query": enhanced_query,
                "status": "success" if result and "No results" not in result else "no_results",
            }
        except Exception as e:
            return {
                "method": "scholar",
                "papers": [],
                "error": str(e),
                "status": "error",
            }


class EnhancedArxivSearcher:
    """arXiv searcher with context-aware query enhancement."""

    def __init__(self):
        self.enhancer = ContextQueryEnhancer()

    def search(
        self,
        claim: dict[str, Any],
        user_data_context: dict[str, Any],
        search_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Search arXiv with context-enhanced query.

        Args:
            claim: Claim from Layer 0
            user_data_context: User data context (unused for literature)
            search_context: Search context from Layer 0

        Returns:
            arXiv search results
        """
        try:
            from biomni.tool.literature import query_arxiv

            enhanced_query = self.enhancer.build_enhanced_query(claim, search_context)

            result = query_arxiv(enhanced_query, max_papers=10)

            return {
                "method": "arxiv",
                "papers": result,
                "enhanced_query": enhanced_query,
                "status": "success" if result and "No papers" not in result else "no_results",
            }
        except Exception as e:
            return {
                "method": "arxiv",
                "papers": [],
                "error": str(e),
                "status": "error",
            }


class EnhancedGroundingSearcher:
    """Google grounding search with context-aware query enhancement."""

    def __init__(self):
        self.enhancer = ContextQueryEnhancer()

    def search(
        self,
        claim: dict[str, Any],
        user_data_context: dict[str, Any],
        search_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Search using Google with context-enhanced query.

        Args:
            claim: Claim from Layer 0
            user_data_context: User data context (unused for literature)
            search_context: Search context from Layer 0

        Returns:
            Grounding search results
        """
        try:
            from biomni.tool.literature import search_google

            enhanced_query = self.enhancer.build_enhanced_query(claim, search_context)

            result = search_google(enhanced_query, num_results=5)

            return {
                "method": "grounding",
                "papers": result,
                "enhanced_query": enhanced_query,
                "status": "success" if result else "no_results",
            }
        except Exception as e:
            return {
                "method": "grounding",
                "papers": [],
                "error": str(e),
                "status": "error",
            }


class EnhancedUserPapersSearcher:
    """User papers searcher - uses pre-loaded context from Layer 0."""

    def __init__(self):
        pass

    def search(
        self,
        claim: dict[str, Any],
        user_data_context: dict[str, Any],
        search_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Search user-provided papers with context.

        Args:
            claim: Claim from Layer 0
            user_data_context: User data context
            search_context: Search context from Layer 0

        Returns:
            User papers search results
        """
        user_papers_context = search_context.get("user_papers_context", [])

        if not user_papers_context:
            return {
                "method": "user_papers",
                "papers": [],
                "status": "no_papers_loaded",
            }

        matched_papers = []

        claim_text = claim.get("text", "").lower()
        entities = claim.get("entities", {})
        genes = [g.lower() for g in entities.get("genes", [])]
        methods = [m.lower() for m in entities.get("methods", [])]

        for paper in user_papers_context:
            if not paper.get("success", False):
                continue

            paper_text = paper.get("text", "").lower()

            if any(g in paper_text for g in genes):
                matched_papers.append(paper)
            elif any(m in paper_text for m in methods):
                matched_papers.append(paper)
            elif claim_text and claim_text[:50] in paper_text:
                matched_papers.append(paper)

        return {
            "method": "user_papers",
            "papers": matched_papers,
            "total_loaded": len(user_papers_context),
            "matched": len(matched_papers),
            "status": "success",
        }


class EnhancedWikiSearcher:
    """Wiki searcher for previously validated content."""

    def __init__(self):
        pass

    def search(
        self,
        claim: dict[str, Any],
        user_data_context: dict[str, Any],
        search_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Search wiki cache for validated content.

        Args:
            claim: Claim from Layer 0
            user_data_context: User data context
            search_context: Search context from Layer 0

        Returns:
            Wiki search results
        """
        return {
            "method": "wiki",
            "papers": [],
            "status": "not_implemented",
            "note": "Wiki lookup requires cached validation store",
        }