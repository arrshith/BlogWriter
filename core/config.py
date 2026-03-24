try:
    from pydantic_settings import BaseSettings, SettingsConfigDict

    class Settings(BaseSettings):
        LLM_PROVIDER: str = "auto"

        GEMINI_MODEL: str = "gemini-3-flash-preview"
        GROQ_MODEL: str = "llama-3.3-70b-versatile"

        TAVILY_API_KEY: str | None = None
        GOOGLE_API_KEY: str | None = None
        GEMINI_API_KEY: str | None = None
        GROQ_API_KEY: str | None = None

        model_config = SettingsConfigDict(env_file=".env", extra="ignore")

except ImportError:
    from pydantic import BaseSettings

    class Settings(BaseSettings):
        LLM_PROVIDER: str = "auto"

        GEMINI_MODEL: str = "gemini-3-flash-preview"
        GROQ_MODEL: str = "llama-3.3-70b-versatile"

        TAVILY_API_KEY: str | None = None
        GOOGLE_API_KEY: str | None = None
        GEMINI_API_KEY: str | None = None
        GROQ_API_KEY: str | None = None

        class Config:
            env_file = ".env"


settings = Settings()
