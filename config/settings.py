"""Application Settings and Configuration."""
import os
from pathlib import Path
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central application settings loaded from environment variables and .env file."""
    
    # LLM Settings
    gemini_api_key: Optional[str] = Field(default=None, alias="GEMINI_API_KEY")
    gemini_model: str = Field(default="gemini-2.5-flash", alias="GEMINI_MODEL")
    
    # LangSmith Observability
    langsmith_tracing: bool = Field(default=False, alias="LANGSMITH_TRACING")
    langsmith_api_key: Optional[str] = Field(default=None, alias="LANGSMITH_API_KEY")
    langsmith_project: str = Field(default="OpportunityPilot", alias="LANGSMITH_PROJECT")
    langsmith_endpoint: str = Field(default="https://api.smith.langchain.com", alias="LANGSMITH_ENDPOINT")
    
    # Notification Settings (Optional)
    sendgrid_api_key: Optional[str] = Field(default=None, alias="SENDGRID_API_KEY")
    sendgrid_from_email: str = Field(default="notifications@opportunitypilot.ai", alias="SENDGRID_FROM_EMAIL")
    pushover_token: Optional[str] = Field(default=None, alias="PUSHOVER_TOKEN")
    pushover_user: Optional[str] = Field(default=None, alias="PUSHOVER_USER")
    
    # System & Storage
    environment: str = Field(default="development", alias="ENVIRONMENT")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    chroma_persist_directory: str = Field(default="./data/storage/chroma", alias="CHROMA_PERSIST_DIRECTORY")
    sqlite_db_path: str = Field(default="./data/storage/opportunity_pilot.db", alias="SQLITE_DB_PATH")
    enable_playwright: bool = Field(default=True, alias="ENABLE_PLAYWRIGHT")
    use_demo_data: bool = Field(default=False, alias="USE_DEMO_DATA")
    
    # Project paths
    project_root: Path = Field(default_factory=lambda: Path(__file__).parent.parent.resolve())
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False
    )
    
    @property
    def has_gemini(self) -> bool:
        """Check if Gemini API key is configured."""
        return bool(self.gemini_api_key and self.gemini_api_key.strip() and self.gemini_api_key != "your_gemini_api_key_here")
    
    @property
    def has_sendgrid(self) -> bool:
        """Check if SendGrid is configured."""
        return bool(self.sendgrid_api_key and self.sendgrid_api_key.strip() and self.sendgrid_api_key != "your_sendgrid_api_key_here")
    
    @property
    def has_pushover(self) -> bool:
        """Check if Pushover is configured."""
        return bool(
            self.pushover_token and self.pushover_token.strip() and self.pushover_token != "your_pushover_app_token_here"
            and self.pushover_user and self.pushover_user.strip() and self.pushover_user != "your_pushover_user_key_here"
        )
    
    def masked_gemini_key(self) -> str:
        """Return masked key for safe UI display."""
        if not self.has_gemini:
            return "Not configured"
        key = self.gemini_api_key.strip()
        if len(key) <= 8:
            return "********"
        return f"{key[:4]}...{key[-4:]}"
    
    def ensure_directories(self) -> None:
        """Ensure necessary storage directories exist."""
        chroma_dir = Path(self.chroma_persist_directory)
        if not chroma_dir.is_absolute():
            chroma_dir = self.project_root / chroma_dir
        chroma_dir.mkdir(parents=True, exist_ok=True)
        
        sqlite_file = Path(self.sqlite_db_path)
        if not sqlite_file.is_absolute():
            sqlite_file = self.project_root / sqlite_file
        sqlite_file.parent.mkdir(parents=True, exist_ok=True)


# Singleton instance
settings = Settings()
settings.ensure_directories()
