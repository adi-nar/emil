"""Configuration loader for Preprocessor Layer 0."""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional

CONFIG_DIR = Path(__file__).parent.parent.parent / "config"


def load_extraction_guide() -> str:
    """Load extraction_guide.md content."""
    guide_path = CONFIG_DIR / "extraction_guide.md"
    with open(guide_path, 'r') as f:
        return f.read()


def load_models_config() -> Dict[str, Any]:
    """Load models.yaml configuration."""
    config_path = CONFIG_DIR / "models.yaml"
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def load_hardware_config() -> Dict[str, Any]:
    """Load hardware.yaml configuration."""
    config_path = CONFIG_DIR / "hardware.yaml"
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def get_hardware_context() -> Dict[str, Any]:
    """Get hardware context - from env or config."""
    # Check for user-specified hardware in environment
    user_specified = os.getenv('HARDWARE_PROFILE', '')
    
    if user_specified:
        return {
            "source": "user_specified",
            "profile": {"custom": user_specified}
        }
    
    # Load from config
    hw_config = load_hardware_config()
    active = hw_config.get('active', 'blackwell')
    profile = hw_config.get('profiles', {}).get(active, {})
    
    return {
        "source": "file",
        "profile": profile
    }


class PreprocessorConfig:
    """Configuration for Preprocessor Layer."""
    
    def __init__(self):
        self.extraction_guide = load_extraction_guide()
        self.models = load_models_config()
        self.hardware_context = get_hardware_context()
    
    def get_llm_config(self) -> Dict[str, Any]:
        """Get LLM configuration for this layer."""
        layer = 'preprocessor'
        provider = self.models.get('provider', 'gemini')
        providers = self.models.get('providers', {})
        provider_cfg = providers.get(provider, {})
        
        return {
            'provider': provider,
            'model': provider_cfg.get('models', {}).get(
                self.models.get('layers', {}).get(layer, 'fast')
            ),
            'temperature': self.models.get('temperatures', {}).get(layer, 0.0),
            'max_tokens': self.models.get('max_tokens', {}).get(layer, 8192)
        }


def get_config() -> PreprocessorConfig:
    """Get preprocessor configuration singleton."""
    return PreprocessorConfig()