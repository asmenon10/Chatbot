from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """
    Manages app stuff and env stuff
    Pydantic auto reads var from env
    """
    AZURE_OPENAI_API_KEY: str
    AZURE_OPENAI_ENDPOINT: str

    model_config = SettingsConfigDict(env_file='.env')

# single instance again
settings = Settings()