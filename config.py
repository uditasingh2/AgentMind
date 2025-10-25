#!/usr/bin/env python3
"""
Configuration Management - Centralized configuration for the agentic reasoning system
Handles API keys, model settings, and other configuration parameters
"""

import os
from typing import Optional, Dict, Any

class Config:
    """Centralized configuration management"""
    
    def __init__(self):
        self.api_key = self._get_api_key()
        self.model = self._get_model()
        self.verbose = self._get_verbose_setting()
    
    def _get_api_key(self) -> str:
        """Get API key from environment or configuration"""
        # Try environment variable first
        api_key = os.getenv('MISTRAL_API_KEY')
        
        if api_key:
            return api_key
        
        # Try .env file
        try:
            if os.path.exists('.env'):
                with open('.env', 'r') as f:
                    for line in f:
                        if line.startswith('MISTRAL_API_KEY='):
                            return line.split('=', 1)[1].strip().strip('"\'')
        except Exception:
            pass
        
        # Fallback to provided key (for testing/demo purposes)
        return "qXK1yIkxikYVV80X99NWS4PS352CyQx0"
    
    def _get_model(self) -> str:
        """Get model name from environment or use default"""
        return os.getenv('MISTRAL_MODEL', 'mistral-small-latest')
    
    def _get_verbose_setting(self) -> bool:
        """Get verbose setting from environment or use default"""
        verbose_str = os.getenv('VERBOSE', 'true').lower()
        return verbose_str in ['true', '1', 'yes', 'on']
    
    def get_config(self) -> Dict[str, Any]:
        """Get complete configuration dictionary"""
        return {
            'api_key': self.api_key,
            'model': self.model,
            'verbose': self.verbose
        }
    
    @classmethod
    def load(cls) -> 'Config':
        """Load configuration (factory method)"""
        return cls()

# Global configuration instance
config = Config.load()

def get_api_key() -> str:
    """Get API key from configuration"""
    return config.api_key

def get_model() -> str:
    """Get model name from configuration"""
    return config.model

def get_verbose() -> bool:
    """Get verbose setting from configuration"""
    return config.verbose

def get_config() -> Dict[str, Any]:
    """Get complete configuration"""
    return config.get_config()

# For backward compatibility
API_KEY = get_api_key()
MODEL = get_model()
VERBOSE = get_verbose()

if __name__ == "__main__":
    print("🔧 CONFIGURATION SYSTEM TEST")
    print("=" * 50)
    
    cfg = get_config()
    print(f"API Key: {cfg['api_key'][:10]}...{cfg['api_key'][-10:]}")
    print(f"Model: {cfg['model']}")
    print(f"Verbose: {cfg['verbose']}")
    
    print("\n✅ Configuration system working correctly!")
