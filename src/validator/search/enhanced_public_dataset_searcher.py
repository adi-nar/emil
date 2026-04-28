"""Layer 1 - Enhanced Public Dataset Searcher
Uses ContextQueryEnhancer + domain-to-database mapping + calls original Biomni functions.
"""

import importlib
from typing import Any

from .context_enhancer import ContextQueryEnhancer
from .public_datasets.database_mapper import DomainToDatabaseMapper


class EnhancedPublicDatasetSearcher:
    """Public dataset searcher with context-aware prompts and domain-based database selection."""

    def __init__(self, max_databases: int = 4):
        self.enhancer = ContextQueryEnhancer()
        self.mapper = DomainToDatabaseMapper(max_databases=max_databases)

    def search(
        self,
        claim: dict[str, Any],
        user_data_context: dict[str, Any],
        search_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Search public databases with context-enhanced prompts.

        Args:
            claim: Claim from Layer 0
            user_data_context: User data context
            search_context: Search context from Layer 0

        Returns:
            Public dataset search results
        """
        database_functions = self.mapper.get_databases_for_search_context(search_context)

        results = {
            "method": "public_datasets",
            "databases_queried": database_functions,
            "search_context_used": bool(search_context.get("data_context")),
            "datasets": [],
        }

        for db_func in database_functions:
            result = self._query_database_with_context(db_func, claim, search_context)
            results["datasets"].append(result)

        return results

    def _query_database_with_context(
        self,
        db_function: str,
        claim: dict[str, Any],
        search_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Query a single database with context-enhanced prompt.

        Args:
            db_function: Name of database function
            claim: Claim from Layer 0
            search_context: Search context

        Returns:
            Database query result
        """
        enhanced_prompt = self.enhancer.build_enhanced_prompt(claim, search_context)

        try:
            module = importlib.import_module("biomni.tool.database")
            func = getattr(module, db_function)

            result = self._call_database_function(func, db_function, enhanced_prompt)

            return {
                "database": db_function,
                "success": True,
                "enhanced_prompt": enhanced_prompt,
                "result": result,
            }

        except ImportError:
            return {
                "database": db_function,
                "success": False,
                "error": f"Could not import biomni.tool.database.{db_function}",
                "enhanced_prompt": enhanced_prompt,
            }
        except AttributeError:
            return {
                "database": db_function,
                "success": False,
                "error": f"Function {db_function} not found",
                "enhanced_prompt": enhanced_prompt,
            }
        except Exception as e:
            return {
                "database": db_function,
                "success": False,
                "error": str(e),
                "enhanced_prompt": enhanced_prompt,
            }

    def _call_database_function(
        self,
        func,
        db_function: str,
        prompt: str,
    ) -> Any:
        """Call database function with appropriate parameters.

        Args:
            func: The database function to call
            db_function: Name of the function
            prompt: Enhanced prompt string

        Returns:
            Result from the database function
        """
        import inspect

        sig = inspect.signature(func)
        param_names = list(sig.parameters.keys())

        if db_function == "query_geo":
            return func(prompt=prompt, max_results=3)
        elif db_function == "query_uniprot":
            return func(prompt=prompt, max_results=3)
        elif db_function == "query_kegg":
            return func(prompt=prompt, verbose=False)
        elif db_function == "query_ensembl":
            return func(prompt=prompt, verbose=False)
        elif db_function == "query_pdb":
            return func(prompt=prompt, max_results=3)
        elif db_function == "query_stringdb":
            return func(prompt=prompt, verbose=False)
        elif db_function == "query_interpro":
            return func(prompt=prompt, max_results=3)
        elif db_function == "query_clinvar":
            return func(prompt=prompt, max_results=3)
        elif db_function == "query_cbioportal":
            return func(prompt=prompt, verbose=False)
        elif db_function == "query_opentarget":
            return func(prompt=prompt, verbose=False)
        elif db_function == "query_gwas_catalog":
            return func(prompt=prompt, max_results=3)
        elif db_function == "query_dbsnp":
            return func(prompt=prompt, max_results=3)
        elif db_function == "query_alpha_fold":
            entities = {"genes": []}
            if "gene" in prompt.lower():
                gene = prompt.split("gene")[-1].strip().split()[0]
                return func(uniprot_id=gene, endpoint="summary")
            return {"error": "No gene available for AlphaFold query"}
        elif db_function == "query_openfda":
            return func(prompt=prompt, max_results=10)
        else:
            if "prompt" in param_names:
                return func(prompt=prompt)
            return {"error": f"Unknown parameters for {db_function}"}


def search_public_datasets(
    claim: dict[str, Any],
    user_data_context: dict[str, Any],
    search_context: dict[str, Any],
) -> dict[str, Any]:
    """Convenience function for public dataset search."""
    searcher = EnhancedPublicDatasetSearcher()
    return searcher.search(claim, user_data_context, search_context)