from typing import Any

from .enhanced_searchers import (
    EnhancedPubMedSearcher,
    EnhancedScholarSearcher,
    EnhancedArxivSearcher,
    EnhancedGroundingSearcher,
    EnhancedUserPapersSearcher,
    EnhancedWikiSearcher,
)
from .enhanced_public_dataset_searcher import EnhancedPublicDatasetSearcher


class SearchOrchestrator:
    """Orchestrate all search methods for Layer 1 Validator.

    Uses search_context to seamlessly handle YES/NO data scenarios:
    - With user data: searches papers relevant to data domain/format
    - Without user data: searches papers AND public datasets

    Uses enhanced searchers that inject context into queries before calling
    original Biomni functions.

    Based on ARCHITECTURE.md - Search Strategy:
    | Method | Source | Purpose |
    |--------|--------|---------|
    | A) Gemini Grounding | Google Search | Recent papers (2-3 years) |
    | B) query_pubmed | Biomni literature | PubMed API results |
    | C) query_scholar | Biomni literature | Google Scholar |
    | D) query_arxiv | Biomni literature | arXiv papers |
    | E) User uploaded papers | Direct processing | User-provided PDFs |
    | F) Wiki lookup | Cached (1hr) | Previously validated |
    | G) Public datasets | Biomni database | Domain-aware database queries |
    """

    @classmethod
    def with_enhanced_searchers(cls, max_databases: int = 4) -> "SearchOrchestrator":
        """Create orchestrator with all enhanced searchers pre-configured.

        Args:
            max_databases: Maximum databases to query for public datasets

        Returns:
            SearchOrchestrator with enhanced searchers
        """
        return cls(
            grounding_searcher=EnhancedGroundingSearcher(),
            pubmed_searcher=EnhancedPubMedSearcher(),
            scholar_searcher=EnhancedScholarSearcher(),
            arxiv_searcher=EnhancedArxivSearcher(),
            user_papers_handler=EnhancedUserPapersSearcher(),
            wiki_searcher=EnhancedWikiSearcher(),
            public_dataset_searcher=EnhancedPublicDatasetSearcher(max_databases=max_databases),
        )

    def __init__(
        self,
        grounding_searcher=None,
        pubmed_searcher=None,
        scholar_searcher=None,
        arxiv_searcher=None,
        user_papers_handler=None,
        wiki_searcher=None,
        public_dataset_searcher=None,
    ):
        """Initialize the orchestrator with search components.

        Args:
            grounding_searcher: Grounding search component
            pubmed_searcher: PubMed search component
            scholar_searcher: Scholar search component
            arxiv_searcher: arXiv search component
            user_papers_handler: User papers handler
            wiki_searcher: Wiki search component
            public_dataset_searcher: Public dataset search (domain-aware)
        """
        self.grounding = grounding_searcher
        self.pubmed = pubmed_searcher
        self.scholar = scholar_searcher
        self.arxiv = arxiv_searcher
        self.user_papers = user_papers_handler
        self.wiki = wiki_searcher
        self.public_datasets = public_dataset_searcher

    def search_all(
        self,
        claim: dict[str, Any],
        user_data_context: dict[str, Any],
        search_context: dict[str, Any] = None,
    ) -> dict[str, Any]:
        """Run search methods for a claim, guided by search_context.

        Args:
            claim: Claim from Layer 0
            user_data_context: User data inspection result
            search_context: Search context from Layer 0 (guides search strategy)

        Returns:
            Combined search results from all methods
        """
        if search_context is None:
            search_context = {}

        results = {
            "claim_id": claim.get("id"),
            "claim_text": claim.get("text"),
            "claim_type": claim.get("claim_type"),
            "search_context_used": bool(search_context),
            "search_results": {},
        }

        results["search_results"]["grounding"] = self._search_grounding(claim, user_data_context, search_context)
        results["search_results"]["pubmed"] = self._search_pubmed(claim, user_data_context, search_context)
        results["search_results"]["scholar"] = self._search_scholar(claim, user_data_context, search_context)
        results["search_results"]["arxiv"] = self._search_arxiv(claim, user_data_context, search_context)
        results["search_results"]["user_papers"] = self._search_user_papers(claim, user_data_context, search_context)
        results["search_results"]["wiki"] = self._search_wiki(claim, user_data_context, search_context)

        has_user_data = search_context.get("has_user_data", False)
        if not has_user_data:
            results["search_results"]["public_datasets"] = self._search_public_datasets(claim, user_data_context, search_context)

        results["total_papers_found"] = sum(
            len(r.get("papers", [])) for r in results["search_results"].values()
        )

        return results

    def _search_grounding(
        self,
        claim: dict[str, Any],
        user_data_context: dict[str, Any],
        search_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Run grounding search.

        Args:
            claim: Claim to search
            user_data_context: User data context
            search_context: Search context guiding the search

        Returns:
            Grounding search results
        """
        if not self.grounding:
            return {"method": "grounding", "papers": [], "status": "not_configured"}

        try:
            return self.grounding.search(claim, user_data_context, search_context)
        except Exception as e:
            return {"method": "grounding", "papers": [], "error": str(e)}

    def _search_pubmed(
        self,
        claim: dict[str, Any],
        user_data_context: dict[str, Any],
        search_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Run PubMed search.

        Args:
            claim: Claim to search
            user_data_context: User data context
            search_context: Search context guiding the search

        Returns:
            PubMed search results
        """
        if not self.pubmed:
            return {"method": "pubmed", "papers": [], "status": "not_configured"}

        try:
            return self.pubmed.search(claim, user_data_context, search_context)
        except Exception as e:
            return {"method": "pubmed", "papers": [], "error": str(e)}

    def _search_scholar(
        self,
        claim: dict[str, Any],
        user_data_context: dict[str, Any],
        search_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Run Google Scholar search.

        Args:
            claim: Claim to search
            user_data_context: User data context
            search_context: Search context guiding the search

        Returns:
            Scholar search results
        """
        if not self.scholar:
            return {"method": "scholar", "papers": [], "status": "not_configured"}

        try:
            return self.scholar.search(claim, user_data_context, search_context)
        except Exception as e:
            return {"method": "scholar", "papers": [], "error": str(e)}

    def _search_arxiv(
        self,
        claim: dict[str, Any],
        user_data_context: dict[str, Any],
        search_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Run arXiv search.

        Args:
            claim: Claim to search
            user_data_context: User data context
            search_context: Search context guiding the search

        Returns:
            arXiv search results
        """
        if not self.arxiv:
            return {"method": "arxiv", "papers": [], "status": "not_configured"}

        try:
            return self.arxiv.search(claim, user_data_context, search_context)
        except Exception as e:
            return {"method": "arxiv", "papers": [], "error": str(e)}

    def _search_user_papers(
        self,
        claim: dict[str, Any],
        user_data_context: dict[str, Any],
        search_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Search user-uploaded papers.

        Args:
            claim: Claim to search
            user_data_context: User data context
            search_context: Search context guiding the search

        Returns:
            User papers results
        """
        if not self.user_papers:
            return {"method": "user_papers", "papers": [], "status": "not_configured"}

        try:
            return self.user_papers.search(claim, user_data_context, search_context)
        except Exception as e:
            return {"method": "user_papers", "papers": [], "error": str(e)}

    def _search_wiki(
        self,
        claim: dict[str, Any],
        user_data_context: dict[str, Any],
        search_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Search wiki for previously validated content.

        Args:
            claim: Claim to search
            user_data_context: User data context
            search_context: Search context guiding the search

        Returns:
            Wiki search results
        """
        if not self.wiki:
            return {"method": "wiki", "papers": [], "status": "not_configured"}

        try:
            return self.wiki.search(claim, user_data_context, search_context)
        except Exception as e:
            return {"method": "wiki", "papers": [], "error": str(e)}

    def _search_public_datasets(
        self,
        claim: dict[str, Any],
        user_data_context: dict[str, Any],
        search_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Search public datasets (UniProt, PDB, GEO, KEGG).

        Args:
            claim: Claim to search
            user_data_context: User data context
            search_context: Search context guiding the search

        Returns:
            Public dataset search results
        """
        if not self.public_datasets:
            return {"method": "public_datasets", "datasets": [], "status": "not_configured"}

        try:
            return self.public_datasets.search(claim, user_data_context, search_context)
        except Exception as e:
            return {"method": "public_datasets", "datasets": [], "error": str(e)}


def run_all_searches(
    claims: list[dict[str, Any]],
    user_data_context: dict[str, Any],
    orchestrator: SearchOrchestrator,
    search_context: dict[str, Any] = None,
) -> list[dict[str, Any]]:
    """Run all searches for multiple claims.

    Args:
        claims: List of claims from Layer 0
        user_data_context: User data context
        orchestrator: Search orchestrator
        search_context: Search context from Layer 0 (guides search strategy)

    Returns:
        List of search results per claim
    """
    if search_context is None:
        search_context = {}

    results = []
    for claim in claims:
        result = orchestrator.search_all(claim, user_data_context, search_context)
        results.append(result)

    return results