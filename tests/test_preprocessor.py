"""
Emil Layer 0 Preprocessor - Test Suite
Uses p1_normalization.json fixture for validation.

Run this after all layers are built.
"""

import json
import sys
from pathlib import Path
from src.preprocessor.parser import run_preprocessor

# Test fixture path
FIXTURE_PATH = Path(__file__).parent.parent / "tests" / "fixtures" / "p1_normalization.json"


def load_fixture():
    """Load the p1_normalization.json test fixture."""
    with open(FIXTURE_PATH, 'r') as f:
        return json.load(f)


def validate_output_structure(output):
    """Validate the output has required structure."""
    errors = []
    
    # Check top-level keys
    required_keys = ['query', 'response_sections', 'claims', 'images', 'hardware_context']
    for key in required_keys:
        if key not in output:
            errors.append(f"Missing top-level key: {key}")
    
    # Check response_sections
    if 'response_sections' in output:
        rs = output['response_sections']
        rs_keys = ['summary', 'key_findings', 'tables', 'conclusion']
        for key in rs_keys:
            if key not in rs:
                errors.append(f"Missing response_sections key: {key}")
    
    # Check claims structure
    if 'claims' in output:
        if not isinstance(output['claims'], list):
            errors.append("claims must be a list")
        else:
            for i, claim in enumerate(output['claims']):
                claim_keys = ['id', 'text', 'pmids', 'claim_type', 'entities', 'initial_confidence']
                for key in claim_keys:
                    if key not in claim:
                        errors.append(f"Claim {i} missing key: {key}")
                
                # Check entities
                if 'entities' in claim:
                    entity_keys = ['genes', 'cell_types', 'methods', 'parameters', 'diseases', 'compartments']
                    for key in entity_keys:
                        if key not in claim['entities']:
                            errors.append(f"Claim {i} entities missing key: {key}")
    
    # Check hardware_context
    if 'hardware_context' in output:
        hc = output['hardware_context']
        if 'source' not in hc:
            errors.append("hardware_context missing 'source'")
        if 'profile' not in hc:
            errors.append("hardware_context missing 'profile'")
    
    return errors


def validate_claim_types(claims):
    """Validate claim types are valid."""
    valid_types = ['method_param', 'finding', 'comparison', 'protocol_step']
    errors = []
    
    for i, claim in enumerate(claims):
        claim_type = claim.get('claim_type', '')
        if claim_type not in valid_types:
            errors.append(f"Claim {i} has invalid claim_type: {claim_type}")
    
    return errors


def validate_confidence_scores(claims):
    """Validate confidence scores are in valid range."""
    errors = []
    
    for i, claim in enumerate(claims):
        confidence = claim.get('initial_confidence', -1)
        if not (0.0 <= confidence <= 1.0):
            errors.append(f"Claim {i} has invalid confidence: {confidence} (must be 0.0-1.0)")
    
    return errors


def run_tests():
    """Run all validation tests."""
    print("=" * 60)
    print("Emil Layer 0 Preprocessor - Test Suite")
    print("=" * 60)
    print()
    
    # Load fixture
    print(f"Loading fixture: {FIXTURE_PATH}")
    fixture = load_fixture()
    print(f"Query: {fixture.get('query', '')[:80]}...")
    print()
    
    # Prepare input
    test_input = {
        "query": fixture.get('query', ''),
        "response_text": fixture.get('response_text', ''),
        "pmids": fixture.get('pmids', []),
        "images": fixture.get('images', []),
        "raw_input": ""
    }
    
    print("Running Preprocessor...")
    print("-" * 40)
    
    try:
        # Run preprocessor
        output = run_preprocessor(test_input)
        
        print("✓ Preprocessor executed successfully")
        print()
        
        # Run validation tests
        print("Running Validation Tests...")
        print("-" * 40)
        
        # Test 1: Output structure
        print("Test 1: Output Structure Validation")
        structure_errors = validate_output_structure(output)
        if structure_errors:
            print("✗ FAILED")
            for err in structure_errors:
                print(f"  - {err}")
        else:
            print("✓ PASSED")
        print()
        
        # Test 2: Claim types
        print("Test 2: Claim Types Validation")
        if 'claims' in output:
            type_errors = validate_claim_types(output['claims'])
            if type_errors:
                print("✗ FAILED")
                for err in type_errors:
                    print(f"  - {err}")
            else:
                print("✓ PASSED")
                print(f"  Claims found: {len(output['claims'])}")
        else:
            print("✗ SKIPPED (no claims in output)")
        print()
        
        # Test 3: Confidence scores
        print("Test 3: Confidence Scores Validation")
        if 'claims' in output:
            confidence_errors = validate_confidence_scores(output['claims'])
            if confidence_errors:
                print("✗ FAILED")
                for err in confidence_errors:
                    print(f"  - {err}")
            else:
                print("✓ PASSED")
                for i, claim in enumerate(output['claims']):
                    print(f"  Claim {i}: {claim.get('claim_type')} - confidence: {claim.get('initial_confidence')}")
        else:
            print("✗ SKIPPED (no claims in output)")
        print()
        
        # Test 4: Expected confidence range
        print("Test 4: Expected Confidence Range")
        expected_range = fixture.get('expected_confidence_range', [0, 1])
        if 'claims' in output and len(output['claims']) > 0:
            avg_confidence = sum(c.get('initial_confidence', 0) for c in output['claims']) / len(output['claims'])
            print(f"  Average confidence: {avg_confidence:.2f}")
            print(f"  Expected range: {expected_range}")
            if expected_range[0] <= avg_confidence <= expected_range[1]:
                print("✓ PASSED - Within expected range")
            else:
                print("✗ WARNING - Outside expected range")
        else:
            print("✗ SKIPPED (no claims)")
        print()
        
        # Test 5: Entity extraction
        print("Test 5: Entity Extraction")
        if 'claims' in output and len(output['claims']) > 0:
            total_entities = {
                'genes': 0,
                'cell_types': 0,
                'methods': 0,
                'parameters': 0,
                'diseases': 0,
                'compartments': 0
            }
            for claim in output['claims']:
                entities = claim.get('entities', {})
                for key in total_entities:
                    if key in entities and isinstance(entities[key], list):
                        total_entities[key] += len(entities[key])
            
            print("  Entities found:")
            for key, count in total_entities.items():
                print(f"    {key}: {count}")
            
            if sum(total_entities.values()) > 0:
                print("✓ PASSED - Entities extracted")
            else:
                print("✗ WARNING - No entities extracted")
        else:
            print("✗ SKIPPED (no claims)")
        print()
        
        # Summary
        print("=" * 60)
        print("Test Summary")
        print("=" * 60)
        print(f"Total claims processed: {len(output.get('claims', []))}")
        print(f"Query: {output.get('query', '')[:60]}...")
        
    except Exception as e:
        print(f"✗ FAILED with exception: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    print()
    print("Test suite complete!")
    return 0


if __name__ == '__main__':
    sys.exit(run_tests())
