"""
Emil Layer 1 (Validator) Test Suite
====================================

This file consolidates all validator tests including:
- Input validation from Layer 0
- User data 3-tier inspection
- Search methods (6 categories)
- Paper processing (PaperTaskExtractor + additional)
- Claim type validators (4 types)
- Bayesian confidence calculation
- End-to-end Layer 0 → Layer 1 integration

Uses fixtures/p1_normalization.json for integration testing.

Run: python tests/test_validator.py
"""

import json
import sys
from pathlib import Path
from typing import Any

# =============================================================================
# FIXTURES
# =============================================================================

FIXTURE_PATH = Path(__file__).parent / "fixtures"


def load_p1_normalization_fixture():
    """Load p1_normalization.json - Layer 0 output fixture."""
    with open(FIXTURE_PATH / "p1_normalization.json", 'r') as f:
        return json.load(f)


# =============================================================================
# TEST 1: INPUT VALIDATION
# =============================================================================

def test_1_1_parse_layer0_output():
    """Test 1.1: Parse Layer 0 output structure."""
    from validator.input_parser import parse_layer0_output

    layer0_output = {
        "query": "test query",
        "claims": [
            {"id": 0, "text": "test", "pmids": ["123"], "claim_type": "method_param",
             "entities": {}, "initial_confidence": 0.5}
        ],
        "images": [],
        "hardware_context": {}
    }

    result = parse_layer0_output(layer0_output)
    assert "query" in result
    assert "claims" in result
    assert len(result["claims"]) == 1
    print("✓ Test 1.1: Layer 0 output parsing passed")


def test_1_2_claim_routing():
    """Test 1.2: Route claims to correct validators by type."""
    from validator.claim_router import route_claims_to_validators

    claims = [
        {"id": 0, "text": "BBKNN n_pcs=20", "claim_type": "method_param"},
        {"id": 1, "text": "B cells cluster together", "claim_type": "finding"},
        {"id": 2, "text": "BBKNN vs Harmony", "claim_type": "comparison"},
        {"id": 3, "text": "Normalize the data", "claim_type": "protocol_step"},
    ]

    routes = route_claims_to_validators(claims)
    assert routes[0] == "method_param_validator"
    assert routes[1] == "finding_validator"
    assert routes[2] == "comparison_validator"
    assert routes[3] == "protocol_step_validator"
    print("✓ Test 1.2: Claim routing passed")


def test_1_3_entity_extraction():
    """Test 1.3: Extract entities from claims."""
    from validator.input_parser import extract_claim_entities

    claim = {
        "id": 0,
        "text": "BBKNN for lupus PBMC",
        "claim_type": "method_param",
        "entities": {
            "genes": ["IFNG"],
            "cell_types": ["B cell", "T cell"],
            "methods": ["BBKNN"],
            "diseases": ["lupus"],
            "parameters": {"n_pcs": 20},
            "compartments": []
        }
    }

    entities = extract_claim_entities(claim)
    assert "BBKNN" in entities["methods"]
    assert "lupus" in entities["diseases"]
    assert "B cell" in entities["cell_types"]
    print("✓ Test 1.3: Entity extraction passed")


# =============================================================================
# TEST 2: USER DATA 3-TIER INSPECTION
# =============================================================================

def test_2_1_tier1_format_detection():
    """Test 2.1: Tier 1 - Format detection."""
    from validator.user_data.tier1_format_detector import Tier1FormatDetector

    detector = Tier1FormatDetector()

    result = detector.detect_from_bytes(b"fake h5ad data", "test.h5ad")
    assert result["detected_format"] == "anndata"
    assert result["file_extension"] == ".h5ad"
    print("✓ Test 2.1: Tier 1 format detection passed")


def test_2_2_tier2_domain_reasoning():
    """Test 2.2: Tier 2 - Domain reasoning (mock LLM)."""
    from validator.user_data.tier2_domain_reasoner import Tier2DomainReasoner

    tier2 = Tier2DomainReasoner(llm=None)

    tier1_output = {
        "detected_format": "anndata",
        "shape": {"rows": 15000, "columns": 20000},
        "sample_columns": []
    }

    result = tier2.infer_domain_from_format("anndata")
    assert "genomics" in result
    print("✓ Test 2.2: Tier 2 domain inference passed")


def test_2_3_tier3_tool_matching():
    """Test 2.3: Tier 3 - Tool matching."""
    from validator.user_data.tier3_tool_matcher import Tier3ToolMatcher

    tier3 = Tier3ToolMatcher()

    result = tier3.match(["genomics"], {"detected_format": "anndata"})
    assert result["tier"] == 3
    print("✓ Test 2.3: Tier 3 tool matching passed")


def test_2_4_user_data_context_builder():
    """Test 2.4: Complete 3-tier context building."""
    from validator.user_data.user_data_context_builder import UserDataContextBuilder

    builder = UserDataContextBuilder()
    result = builder.build_context(user_specified_domain="genomics")

    assert "user_data_context" in result
    ctx = result["user_data_context"]
    assert ctx["tier3_verification"]["detected_domain"] == "genomics"
    print("✓ Test 2.4: User data context builder passed")


# =============================================================================
# TEST 3: SEARCH METHODS
# =============================================================================

def test_3_1_grounding_query_builder():
    """Test 3.1: Grounding query builder per claim type."""
    from validator.search.grounding.grounding_query_builder import GroundingQueryBuilder

    builder = GroundingQueryBuilder()

    claim = {"id": 0, "text": "BBKNN n_pcs=20", "claim_type": "method_param", "entities": {}}
    user_ctx = {"user_data_context": {"summary": {"domain": "genomics"}}}

    query = builder.build_query(claim, user_ctx)
    assert "BBKNN" in query
    assert "2023 2024" in query
    print("✓ Test 3.1: Grounding query builder passed")


def test_3_2_pubmed_query_builder():
    """Test 3.2: PubMed query builder."""
    from validator.search.pubmed.pubmed_query_builder import PubMedQueryBuilder

    builder = PubMedQueryBuilder()

    claim = {"id": 0, "text": "BBKNN", "claim_type": "method_param", "entities": {}}

    query = builder.build_query(claim, {})
    assert "BBKNN" in query
    assert "[tiab]" in query
    print("✓ Test 3.2: PubMed query builder passed")


def test_3_3_search_orchestrator():
    """Test 3.3: Search orchestrator coordinates all methods."""
    from validator.search.orchestrator import SearchOrchestrator

    orchestrator = SearchOrchestrator()

    claim = {"id": 0, "text": "test", "claim_type": "method_param", "entities": {}}
    user_ctx = {"user_data_context": {"summary": {}}}

    result = orchestrator.search_all(claim, user_ctx)

    assert "search_results" in result
    assert "grounding" in result["search_results"]
    assert "pubmed" in result["search_results"]
    print("✓ Test 3.3: Search orchestrator passed")


# =============================================================================
# TEST 4: PAPER PROCESSING
# =============================================================================

def test_4_1_paper_task_extractor():
    """Test 4.1: PaperTaskExtractor wrapper."""
    from validator.paper.paper_task_extractor import PaperTaskExtractorWrapper

    wrapper = PaperTaskExtractorWrapper(llm=None)

    paper_text = "We used BBKNN with n_pcs=20 for batch correction."
    result = wrapper.extract(paper_text)

    assert "tasks" in result
    assert "databases" in result
    assert "software" in result
    print("✓ Test 4.1: PaperTaskExtractor wrapper passed")


def test_4_2_additional_info_extractor():
    """Test 4.2: Additional info extractor (methodology, params, etc.)."""
    from validator.paper.additional_info_extractor import AdditionalInfoExtractor

    extractor = AdditionalInfoExtractor(llm=None)

    paper_text = "We performed batch correction using BBKNN (n_pcs=20). Dataset: 15000 cells, 10x Genomics."

    result = extractor._extract_metadata(paper_text[:5000])

    assert "title" in result or result == {}
    print("✓ Test 4.2: Additional info extractor passed")


def test_4_3_paper_merger():
    """Test 4.3: Merge original + additional outputs."""
    from validator.paper.paper_merger import PaperMerger

    merger = PaperMerger()

    original = {
        "tasks": [{"task_name": "test_task"}],
        "databases": [],
        "software": [{"name": "scanpy"}]
    }

    additional = {
        "metadata": {"pmid": "12345"},
        "methodology": "batch correction",
        "parameters": {"n_pcs": 20},
        "tools_used": ["BBKNN"],
        "workflow_steps": {},
        "dataset_info": {},
        "findings": "test",
        "relevance_to_user_data": "test"
    }

    result = merger.merge(original, additional)

    assert "original" in result
    assert "metadata" in result
    assert result["parameters"] == {"n_pcs": 20}
    print("✓ Test 4.3: Paper merger passed")


# =============================================================================
# TEST 5: CLAIM TYPE VALIDATORS
# =============================================================================

def test_5_1_method_param_validator():
    """Test 5.1: method_param claim validation."""
    from validator.strategies.method_param_validator import validate_method_param

    claim = {
        "id": 0,
        "text": "BBKNN with n_pcs=20",
        "claim_type": "method_param",
        "entities": {"methods": ["BBKNN"], "parameters": {"n_pcs": 20}}
    }

    supporting_papers = [
        {"workflow": {"parameters": {"n_pcs": 20}, "tools_used": ["BBKNN"]}},
    ]

    result = validate_method_param(claim, supporting_papers)
    assert result["validation_type"] == "method_param"
    print("✓ Test 5.1: method_param validator passed")


def test_5_2_finding_validator():
    """Test 5.2: finding claim validation."""
    from validator.strategies.finding_validator import validate_finding

    claim = {
        "id": 1,
        "text": "B cells form distinct clusters",
        "claim_type": "finding"
    }

    supporting_papers = [
        {"findings": "B cells formed distinct clusters in lupus patients"}
    ]

    result = validate_finding(claim, supporting_papers)
    assert result["validation_type"] == "finding"
    print("✓ Test 5.2: finding validator passed")


def test_5_3_comparison_validator():
    """Test 5.3: comparison claim validation."""
    from validator.strategies.comparison_validator import validate_comparison

    claim = {
        "id": 2,
        "text": "BBKNN outperforms Harmony",
        "claim_type": "comparison"
    }

    supporting_papers = [
        {"workflow": {"tools_used": ["BBKNN", "Harmony"]}, "findings": "BBKNN better than Harmony"}
    ]

    result = validate_comparison(claim, supporting_papers)
    assert result["validation_type"] == "comparison"
    print("✓ Test 5.3: comparison validator passed")


def test_5_4_protocol_step_validator():
    """Test 5.4: protocol_step claim validation."""
    from validator.strategies.protocol_step_validator import validate_protocol_step

    claim = {
        "id": 3,
        "text": "Normalize the data",
        "claim_type": "protocol_step"
    }

    supporting_papers = [
        {"workflow": {"methodology_steps": ["QC", "Normalize", "Cluster"]}}
    ]

    result = validate_protocol_step(claim, supporting_papers)
    assert result["validation_type"] == "protocol_step"
    print("✓ Test 5.4: protocol_step validator passed")


def test_5_5_validation_orchestrator():
    """Test 5.5: Route to correct validator."""
    from validator.strategies.validation_orchestrator import ValidationOrchestrator

    orchestrator = ValidationOrchestrator()

    claims = [
        {"id": 0, "claim_type": "method_param", "text": "test"},
        {"id": 1, "claim_type": "finding", "text": "test"},
    ]

    results = orchestrator.validate_all(claims, {})
    assert len(results) == 2
    print("✓ Test 5.5: Validation orchestrator passed")


# =============================================================================
# TEST 6: BAYESIAN CONFIDENCE
# =============================================================================

def test_6_1_confidence_update():
    """Test 6.1: Calculate confidence update."""
    from validator.confidence_calculator import calculate_confidence_update

    prior = 0.70
    supporting_papers = [
        {"confidence_weight": 1.5},
        {"confidence_weight": 1.4},
    ]
    contradicting_papers = []

    result = calculate_confidence_update(prior, supporting_papers, contradicting_papers)

    assert "updated_confidence" in result
    assert result["updated_confidence"] > prior
    print("✓ Test 6.1: Confidence update passed")


def test_6_2_contradiction_handling():
    """Test 6.2: Handle contradicting papers."""
    from validator.confidence_calculator import calculate_confidence_update

    prior = 0.70
    supporting_papers = [{"confidence_weight": 1.5}]
    contradicting_papers = [{"pmid": "12345", "evidence_strength": "strong"}]

    result = calculate_confidence_update(prior, supporting_papers, contradicting_papers)

    assert result["updated_confidence"] < prior
    print("✓ Test 6.2: Contradiction handling passed")


def test_6_3_confidence_clamping():
    """Test 6.3: Clamp confidence to 0.0-1.0."""
    from validator.confidence_calculator import clamp_confidence

    assert clamp_confidence(1.5) == 1.0
    assert clamp_confidence(-0.5) == 0.0
    assert clamp_confidence(0.75) == 0.75
    print("✓ Test 6.3: Confidence clamping passed")


# =============================================================================
# TEST 7: END-TO-END INTEGRATION
# =============================================================================

def test_7_1_full_layer0_to_layer1_flow():
    """Test 7.1: Complete Preprocessor → Validator flow."""
    from src.preprocessor.parser import run_preprocessor
    from validator.input_parser import parse_layer0_output
    from validator.user_data.user_data_context_builder import UserDataContextBuilder
    from validator.search.orchestrator import SearchOrchestrator

    print("\n" + "="*60)
    print("INTEGRATION TEST: Layer 0 → Layer 1")
    print("="*60)

    fixture = load_p1_normalization_fixture()

    print("\n[Step 1] Running Layer 0 (Preprocessor)...")
    preprocessor_input = {
        "query": fixture.get("query", ""),
        "response_text": fixture.get("response_text", ""),
        "pmids": fixture.get("pmids", []),
        "images": fixture.get("images", []),
        "raw_input": ""
    }

    layer0_output = run_preprocessor(preprocessor_input)
    print(f"  ✓ Claims extracted: {len(layer0_output.get('claims', []))}")

    print("\n[Step 2] Parsing Layer 0 output for Layer 1...")
    parsed_input = parse_layer0_output(layer0_output)
    print(f"  ✓ Claims parsed: {len(parsed_input.get('claims', []))}")

    print("\n[Step 3] Building user data context...")
    user_context = UserDataContextBuilder().build_context(
        user_specified_domain="genomics"
    )
    print(f"  ✓ Domain detected: {user_context['user_data_context']['summary']['domain']}")

    print("\n[Step 4] Running search orchestrator...")
    orchestrator = SearchOrchestrator()

    claims = parsed_input.get("claims", [])
    search_results = []

    for claim in claims[:2]:
        result = orchestrator.search_all(claim, user_context)
        search_results.append(result)

    print(f"  ✓ Searches completed: {len(search_results)}")

    print("\n[Step 5] Validating claims...")
    from validator.strategies.validation_orchestrator import ValidationOrchestrator
    validator = ValidationOrchestrator()

    validation_results = validator.validate_all(claims, {})
    print(f"  ✓ Validations completed: {len(validation_results)}")

    print("\n[Step 6] Formatting output for Layer 2...")
    from validator.output_formatter import format_for_layer2
    layer2_input = format_for_layer2(validation_results, user_context)

    assert "validated_claims" in layer2_input
    assert "user_data_context" in layer2_input

    print(f"  ✓ Output formatted: {len(layer2_input['validated_claims'])} claims validated")

    print("\n" + "="*60)
    print("INTEGRATION TEST PASSED ✓")
    print("="*60)

    return layer2_input


# =============================================================================
# MAIN TEST RUNNER
# =============================================================================

def run_all_tests():
    """Run all validator tests in order."""
    print("="*60)
    print("Emil Layer 1 (Validator) - Test Suite")
    print("="*60)
    print()

    tests = [
        ("Input Validation", [
            test_1_1_parse_layer0_output,
            test_1_2_claim_routing,
            test_1_3_entity_extraction,
        ]),
        ("User Data 3-Tier", [
            test_2_1_tier1_format_detection,
            test_2_2_tier2_domain_reasoning,
            test_2_3_tier3_tool_matching,
            test_2_4_user_data_context_builder,
        ]),
        ("Search Methods", [
            test_3_1_grounding_query_builder,
            test_3_2_pubmed_query_builder,
            test_3_3_search_orchestrator,
        ]),
        ("Paper Processing", [
            test_4_1_paper_task_extractor,
            test_4_2_additional_info_extractor,
            test_4_3_paper_merger,
        ]),
        ("Claim Validators", [
            test_5_1_method_param_validator,
            test_5_2_finding_validator,
            test_5_3_comparison_validator,
            test_5_4_protocol_step_validator,
            test_5_5_validation_orchestrator,
        ]),
        ("Bayesian Confidence", [
            test_6_1_confidence_update,
            test_6_2_contradiction_handling,
            test_6_3_confidence_clamping,
        ]),
        ("Integration (Layer 0 → Layer 1)", [
            test_7_1_full_layer0_to_layer1_flow,
        ]),
    ]

    passed = 0
    failed = 0

    for category, test_funcs in tests:
        print(f"\n{'='*40}")
        print(f"{category}")
        print(f"{'='*40}")

        for test_func in test_funcs:
            try:
                test_func()
                passed += 1
            except Exception as e:
                print(f"✗ FAILED: {test_func.__name__}")
                print(f"  Error: {str(e)}")
                import traceback
                traceback.print_exc()
                failed += 1

    print("\n" + "="*60)
    print(f"Test Results: {passed} passed, {failed} failed")
    print("="*60)

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(run_all_tests())