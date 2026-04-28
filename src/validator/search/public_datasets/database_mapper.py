"""Layer 1 - Domain to Database Mapper
Maps detected domain from Layer 0 to appropriate Biomni database functions.
"""

from typing import Any, Optional

DOMAIN_TO_DATABASES = {
    "genomics": [
        "query_geo",
        "query_ensembl",
        "query_dbsnp",
        "query_uniprot",
    ],
    "cell_biology": [
        "query_stringdb",
        "query_uniprot",
        "query_alphafold",
        "query_interpro",
    ],
    "immunology": [
        "query_uniprot",
        "query_stringdb",
        "query_clinvar",
        "query_opentarget",
    ],
    "bioimaging": [
        "query_pdb",
        "query_alphafold",
        "query_interpro",
    ],
    "bioinformatics": [
        "query_geo",
        "query_kegg",
        "query_uniprot",
        "query_ensembl",
    ],
    "genetics": [
        "query_clinvar",
        "query_dbsnp",
        "query_ensembl",
        "query_gwas_catalog",
    ],
    "molecular_biology": [
        "query_uniprot",
        "query_alphafold",
        "query_interpro",
        "query_pdb",
    ],
    "cancer_biology": [
        "query_cbioportal",
        "query_clinvar",
        "query_stringdb",
        "query_opentarget",
    ],
    "proteomics": [
        "query_uniprot",
        "query_alphafold",
        "query_interpro",
        "query_pdb",
    ],
    "microbiology": [
        "query_uniprot",
        "query_kegg",
        "query_stringdb",
    ],
    "biochemistry": [
        "query_uniprot",
        "query_pdb",
        "query_kegg",
    ],
    "systems_biology": [
        "query_kegg",
        "query_stringdb",
        "query_opentarget",
    ],
    "pharmacology": [
        "query_opentarget",
        "query_uniprot",
        "query_clinvar",
        "query_openfda",
    ],
    "physiology": [
        "query_kegg",
        "query_uniprot",
        "query_stringdb",
    ],
    "pathology": [
        "query_clinvar",
        "query_cbioportal",
        "query_gwas_catalog",
    ],
    "biophysics": [
        "query_pdb",
        "query_alphafold",
        "query_interpro",
    ],
    "synthetic_biology": [
        "query_uniprot",
        "query_kegg",
        "query_pdb",
    ],
    "bioengineering": [
        "query_pdb",
        "query_uniprot",
        "query_alphafold",
    ],
    "general": [
        "query_uniprot",
        "query_kegg",
        "query_geo",
    ],
}

DATABASE_FUNCTION_IMPORT_PATH = "biomni.tool.database"


class DomainToDatabaseMapper:
    """Maps detected domain to appropriate database functions."""

    def __init__(self, max_databases: int = 4):
        """Initialize mapper.

        Args:
            max_databases: Maximum number of databases to query per claim
        """
        self.max_databases = max_databases

    def get_databases_for_domain(
        self,
        domain: Optional[str],
        fallback: list[str] = None,
    ) -> list[str]:
        """Get list of database functions for the given domain.

        Args:
            domain: Domain detected by Layer 0
            fallback: Default databases if domain not found

        Returns:
            List of database function names to query
        """
        if fallback is None:
            fallback = ["query_uniprot", "query_kegg", "query_geo"]

        if not domain:
            return fallback

        domain_lower = domain.lower().strip()

        databases = DOMAIN_TO_DATABASES.get(domain_lower, fallback)

        return databases[:self.max_databases]

    def get_databases_for_search_context(
        self,
        search_context: dict[str, Any],
    ) -> list[str]:
        """Get databases to query based on search context from Layer 0.

        Args:
            search_context: Search context containing data_context with domain

        Returns:
            List of database function names
        """
        data_context = search_context.get("data_context", {})

        if not data_context:
            return ["query_uniprot", "query_kegg", "query_geo"]

        domain = data_context.get("domain")
        format_type = data_context.get("format")

        if format_type == "anndata":
            return ["query_geo", "query_uniprot", "query_kegg", "query_ensembl"]

        return self.get_databases_for_domain(domain)

    def build_database_queries(
        self,
        claim: dict[str, Any],
        database_functions: list[str],
    ) -> list[dict[str, Any]]:
        """Build query parameters for each database function.

        Args:
            claim: Claim from Layer 0
            database_functions: List of database function names to query

        Returns:
            List of query configs with function name and parameters
        """
        queries = []

        claim_text = claim.get("text", "")
        entities = claim.get("entities", {})
        genes = entities.get("genes", [])
        cell_types = entities.get("cell_types", [])
        methods = entities.get("methods", [])

        for db_func in database_functions:
            query_config = {
                "function": db_func,
                "prompt": self._build_prompt_for_database(db_func, claim_text, entities),
            }
            queries.append(query_config)

        return queries

    def _build_prompt_for_database(
        self,
        db_function: str,
        claim_text: str,
        entities: dict[str, Any],
    ) -> str:
        """Build appropriate prompt for each database function.

        Args:
            db_function: Database function name
            claim_text: Original claim text
            entities: Extracted entities from claim

        Returns:
            Prompt string for the database function
        """
        genes = entities.get("genes", [])
        diseases = entities.get("diseases", [])
        cell_types = entities.get("cell_types", [])

        if db_function == "query_geo":
            if genes:
                return f"Find gene expression datasets for {genes[0]} in {diseases[0] if diseases else 'human'}"
            return f"Find gene expression datasets related to {claim_text[:100]}"

        elif db_function == "query_uniprot":
            if genes:
                return f"Find protein information for {genes[0]}"
            return f"Find protein data related to {claim_text[:100]}"

        elif db_function == "query_kegg":
            if diseases:
                return f"Find pathways related to {diseases[0]}"
            return f"Find pathways related to {claim_text[:100]}"

        elif db_function == "query_ensembl":
            if genes:
                return f"Get genomic information for {genes[0]}"
            return f"Get genomic data related to {claim_text[:100]}"

        elif db_function == "query_pdb":
            if genes:
                return f"Find protein structures for {genes[0]}"
            return f"Find protein structures related to {claim_text[:100]}"

        elif db_function == "query_alphafold":
            if genes:
                return f"Find AlphaFold predictions for {genes[0]}"
            return f"Find protein structure predictions related to {claim_text[:100]}"

        elif db_function == "query_stringdb":
            if genes:
                return f"Find protein interactions for {genes[0]}"
            return f"Find protein interactions related to {claim_text[:100]}"

        elif db_function == "query_clinvar":
            if genes:
                return f"Find variants in {genes[0]}"
            return f"Find genetic variants related to {claim_text[:100]}"

        elif db_function == "query_cbioportal":
            if diseases:
                return f"Find cancer genomics data for {diseases[0]}"
            return f"Find cancer genomics data related to {claim_text[:100]}"

        else:
            return claim_text[:200]


def get_databases_for_domain(domain: Optional[str]) -> list[str]:
    """Convenience function to get databases for a domain."""
    mapper = DomainToDatabaseMapper()
    return mapper.get_databases_for_domain(domain)


def get_databases_for_search_context(search_context: dict[str, Any]) -> list[str]:
    """Convenience function to get databases from search context."""
    mapper = DomainToDatabaseMapper()
    return mapper.get_databases_for_search_context(search_context)