"""Layer 1 - Public Dataset Searcher
Searches public databases (UniProt, PDB, GEO, etc.) based on domain from search_context.
Uses Biomni's database.py functions.
"""

from typing import Any, Optional
import importlib

from .database_mapper import DomainToDatabaseMapper, get_databases_for_search_context


class PublicDatasetSearcher:
    """Search public databases based on domain from Layer 0."""

    def __init__(self, max_databases: int = 4):
        """Initialize the public dataset searcher.

        Args:
            max_databases: Maximum databases to query per claim
        """
        self.mapper = DomainToDatabaseMapper(max_databases=max_databases)

    def search(
        self,
        claim: dict[str, Any],
        user_data_context: dict[str, Any],
        search_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Search public databases for a claim.

        Args:
            claim: Claim from Layer 0
            user_data_context: User data inspection result
            search_context: Search context from Layer 0 (contains domain info)

        Returns:
            Results from public database searches
        """
        database_functions = get_databases_for_search_context(search_context)

        results = {
            "method": "public_datasets",
            "databases_queried": database_functions,
            "datasets": [],
        }

        for db_func in database_functions:
            try:
                result = self._query_database(db_func, claim, search_context)
                results["datasets"].append(result)
            except Exception as e:
                results["datasets"].append({
                    "database": db_func,
                    "success": False,
                    "error": str(e),
                })

        return results

    def _query_database(
        self,
        db_function: str,
        claim: dict[str, Any],
        search_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Query a single database function.

        Args:
            db_function: Name of database function to call
            claim: Claim from Layer 0
            search_context: Search context

        Returns:
            Database query result
        """
        prompt = self._build_prompt_for_db(db_function, claim, search_context)

        try:
            module = importlib.import_module("biomni.tool.database")
            func = getattr(module, db_function)

            if db_function == "query_geo":
                result = func(prompt=prompt, max_results=3)
            elif db_function == "query_uniprot":
                result = func(prompt=prompt, max_results=3)
            elif db_function == "query_kegg":
                result = func(prompt=prompt, verbose=False)
            elif db_function == "query_ensembl":
                result = func(prompt=prompt, verbose=False)
            elif db_function == "query_pdb":
                result = func(prompt=prompt, max_results=3)
            elif db_function == "query_alphafold":
                entities = claim.get("entities", {})
                genes = entities.get("genes", [])
                if genes:
                    result = func(uniprot_id=genes[0], endpoint="summary")
                else:
                    result = {"error": "No gene available for AlphaFold query"}
            elif db_function == "query_stringdb":
                result = func(prompt=prompt, verbose=False)
            elif db_function == "query_clinvar":
                result = func(prompt=prompt, max_results=3)
            elif db_function == "query_cbioportal":
                result = func(prompt=prompt, verbose=False)
            elif db_function == "query_interpro":
                result = func(prompt=prompt, max_results=3)
            elif db_function == "query_opentarget":
                result = func(prompt=prompt, verbose=False)
            elif db_function == "query_gwas_catalog":
                result = func(prompt=prompt, max_results=3)
            elif db_function == "query_dbsnp":
                result = func(prompt=prompt, max_results=3)
            elif db_function == "query_openfda":
                result = func(prompt=prompt, max_results=10)
            else:
                result = {"error": f"Unknown database function: {db_function}"}

            return {
                "database": db_function,
                "success": True,
                "result": result,
            }

        except ImportError:
            return {
                "database": db_function,
                "success": False,
                "error": f"Could not import biomni.tool.database.{db_function}",
            }
        except AttributeError:
            return {
                "database": db_function,
                "success": False,
                "error": f"Function {db_function} not found in database module",
            }
        except Exception as e:
            return {
                "database": db_function,
                "success": False,
                "error": str(e),
            }

    def _build_prompt_for_db(
        self,
        db_function: str,
        claim: dict[str, Any],
        search_context: dict[str, Any],
    ) -> str:
        """Build appropriate prompt for each database function.

        Args:
            db_function: Database function name
            claim: Claim from Layer 0
            search_context: Search context

        Returns:
            Prompt string
        """
        claim_text = claim.get("text", "")[:150]
        entities = claim.get("entities", {})
        genes = entities.get("genes", [])
        diseases = entities.get("diseases", [])

        prompts = {
            "query_geo": f"Find gene expression datasets for {genes[0] if genes else claim_text}",
            "query_uniprot": f"Find protein information for {genes[0] if genes else claim_text}",
            "query_kegg": f"Find pathways related to {diseases[0] if diseases else claim_text}",
            "query_ensembl": f"Get genomic information for {genes[0] if genes else claim_text}",
            "query_pdb": f"Find protein structures for {genes[0] if genes else claim_text}",
            "query_stringdb": f"Find protein interactions for {genes[0] if genes else claim_text}",
            "query_clinvar": f"Find variants in {genes[0] if genes else claim_text}",
            "query_cbioportal": f"Find cancer data for {diseases[0] if diseases else claim_text}",
            "query_interpro": f"Find protein domain information for {genes[0] if genes else claim_text}",
            "query_opentarget": f"Find drug targets related to {diseases[0] if diseases else claim_text}",
            "query_gwas_catalog": f"Find GWAS studies for {diseases[0] if diseases else claim_text}",
            "query_dbsnp": f"Find SNPs in {genes[0] if genes else claim_text}",
            "query_openfda": f"Find drug adverse events for {claim_text}",
        }

        return prompts.get(db_function, claim_text)


def search_public_datasets(
    claim: dict[str, Any],
    user_data_context: dict[str, Any],
    search_context: dict[str, Any],
) -> dict[str, Any]:
    """Convenience function to search public datasets.

    Args:
        claim: Claim from Layer 0
        user_data_context: User data context
        search_context: Search context from Layer 0

    Returns:
        Public dataset search results
    """
    searcher = PublicDatasetSearcher()
    return searcher.search(claim, user_data_context, search_context)