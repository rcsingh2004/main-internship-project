import os
from typing import Dict, Any

class AppConfig:
    """Application configuration settings."""
    
    def __init__(self):
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from environment variables."""
        return {
            'google_api_key': os.getenv('GOOGLE_API_KEY'),
            'app_name': os.getenv('APP_NAME', 'AI Content Summarizer & Chat Platform'),
            'app_version': os.getenv('APP_VERSION', '1.0.0'),
            'debug': os.getenv('DEBUG', 'False').lower() == 'true',
            'max_file_size_mb': int(os.getenv('MAX_FILE_SIZE_MB', '50')),
            'allowed_file_types': os.getenv('ALLOWED_FILE_TYPES', 'pdf').split(','),
            'youtube_max_duration_minutes': int(os.getenv('YOUTUBE_MAX_DURATION_MINUTES', '60')),
            'max_chat_history': int(os.getenv('MAX_CHAT_HISTORY', '50')),
            'default_model': os.getenv('DEFAULT_MODEL', 'gemini-pro')
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        return self.config.get(key, default)
    
    def get_all(self) -> Dict[str, Any]:
        """Get all configuration values."""
        return self.config.copy()
