"""Emil Preprocessor - Layer 0

Parses GPT response text and extracts structured claims with entities and initial confidence.
"""

from src.preprocessor.parser import (
    run_preprocessor,
    parse_response_text,
    extract_claims_with_prompts
)

from src.preprocessor.models import (
    PreprocessorInput,
    PreprocessorOutput,
    Claim,
    EntityExtraction,
    ResponseSections,
    HardwareContext,
    HardwareProfile
)

from src.preprocessor.config import (
    get_config,
    PreprocessorConfig,
    load_extraction_guide,
    load_models_config,
    load_hardware_config,
    get_hardware_context
)

__all__ = [
    # Main functions
    'run_preprocessor',
    'parse_response_text',
    'extract_claims_with_prompts',
    
    # Models
    'PreprocessorInput',
    'PreprocessorOutput',
    'Claim',
    'EntityExtraction',
    'ResponseSections',
    'HardwareContext',
    'HardwareProfile',
    
    # Config
    'get_config',
    'PreprocessorConfig',
    'load_extraction_guide',
    'load_models_config',
    'load_hardware_config',
    'get_hardware_context',
]