from typing import Any


def parse_layer0_output(layer0_output: dict[str, Any]) -> dict[str, Any]:
    """Parse and validate output from Layer 0 (Preprocessor).

    Args:
        layer0_output: Raw output from Layer 0 containing claims, query, etc.

    Returns:
        Parsed and validated input for Layer 1

    Raises:
        ValueError: If required fields are missing
    """
    required_fields = ["query", "claims"]
    for field in required_fields:
        if field not in layer0_output:
            raise ValueError(f"Missing required field in Layer 0 output: {field}")

    parsed = {
        "query": layer0_output["query"],
        "claims": _parse_claims(layer0_output["claims"]),
        "images": layer0_output.get("images", []),
        "hardware_context": layer0_output.get("hardware_context", {}),
    }

    if "pmids" in layer0_output:
        parsed["pmids"] = layer0_output["pmids"]

    if "raw_input" in layer0_output:
        parsed["raw_input"] = layer0_output["raw_input"]

    parsed["search_context"] = _parse_search_context(layer0_output)

    parsed["user_data_info"] = layer0_output.get("user_data_info")
    parsed["user_papers_loaded"] = layer0_output.get("user_papers_loaded", False)
    parsed["user_papers_context"] = layer0_output.get("user_papers_context", [])

    return parsed


def _parse_search_context(layer0_output: dict[str, Any]) -> dict[str, Any]:
    """Parse search context from Layer 0 output.

    Args:
        layer0_output: Layer 0 output

    Returns:
        Search context dictionary with context for guiding searches
    """
    search_context = layer0_output.get("search_context", {})

    return {
        "prompt_context": search_context.get("prompt_context", ""),
        "data_context": search_context.get("data_context"),
        "raw_input_context": search_context.get("raw_input_context", ""),
        "has_user_data": search_context.get("has_user_data", False),
        "has_user_papers": search_context.get("has_user_papers", False),
    }


def _parse_claims(claims: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Parse and validate individual claims from Layer 0.

    Args:
        claims: List of claims from Layer 0

    Returns:
        List of validated claim objects
    """
    validated_claims = []

    for claim in claims:
        validated_claim = {
            "id": claim.get("id"),
            "text": claim.get("text", ""),
            "pmids": claim.get("pmids", []),
            "claim_type": claim.get("claim_type"),
            "entities": claim.get("entities", {}),
            "initial_confidence": claim.get("initial_confidence", 0.5),
        }

        if not validated_claim["id"]:
            raise ValueError(f"Claim missing required 'id' field")

        if not validated_claim["claim_type"]:
            raise ValueError(f"Claim {validated_claim['id']} missing 'claim_type'")

        validated_claims.append(validated_claim)

    return validated_claims


def extract_claim_entities(claim: dict[str, Any]) -> dict[str, list[str]]:
    """Extract and categorize entities from a claim.

    Args:
        claim: Individual claim object

    Returns:
        Dictionary of categorized entities
    """
    entities = claim.get("entities", {})

    return {
        "genes": entities.get("genes", []),
        "cell_types": entities.get("cell_types", []),
        "methods": entities.get("methods", []),
        "diseases": entities.get("diseases", []),
        "compartments": entities.get("compartments", []),
    }


def get_claim_search_terms(claim: dict[str, Any]) -> list[str]:
    """Generate search terms from a claim for literature search.

    Args:
        claim: Individual claim object

    Returns:
        List of search term strings
    """
    terms = []

    terms.append(claim["text"])

    entities = extract_claim_entities(claim)
    for category, values in entities.items():
        if values:
            terms.extend(values)

    claim_type = claim.get("claim_type", "")
    if claim_type == "method_param":
        if "method" in entities and entities["method"]:
            methods = entities["method"]
            if isinstance(methods, list):
                terms.extend(methods)
            else:
                terms.append(str(methods))

    return terms


def get_search_context_terms(search_context: dict[str, Any]) -> list[str]:
    """Extract search terms from search context.

    Args:
        search_context: Search context from Layer 0

    Returns:
        List of context-enhanced search terms
    """
    terms = []

    prompt_ctx = search_context.get("prompt_context", "")
    if prompt_ctx:
        terms.append(prompt_ctx)

    data_ctx = search_context.get("data_context")
    if data_ctx:
        domain = data_ctx.get("domain")
        if domain:
            terms.append(domain)

        format_type = data_ctx.get("format")
        if format_type:
            terms.append(format_type)

        tools = data_ctx.get("tools", [])
        if tools:
            terms.extend(tools[:3])

    return terms


def merge_search_terms(
    claim_terms: list[str],
    context_terms: list[str],
) -> list[str]:
    """Merge claim terms with context terms, avoiding duplicates.

    Args:
        claim_terms: Terms from claim
        context_terms: Terms from search context

    Returns:
        Combined, deduplicated list of terms
    """
    seen = set()
    merged = []

    for term in claim_terms + context_terms:
        term_lower = term.lower().strip()
        if term_lower and term_lower not in seen:
            seen.add(term_lower)
            merged.append(term)

    return merged


def should_search_public_datasets(search_context: dict[str, Any]) -> bool:
    """Determine if public dataset search is needed.

    Args:
        search_context: Search context from Layer 0

    Returns:
        True if public dataset search should be performed
    """
    has_user_data = search_context.get("has_user_data", False)

    return not has_user_data