from pydantic_settings import BaseSettings


class AtlassianSettings(BaseSettings):
    base_url: str = ""
    email: str = ""
    api_token: str = ""

    model_config = {"env_prefix": "ATLASSIAN_"}


class OllamaSettings(BaseSettings):
    base_url: str = "http://localhost:11434"
    model: str = "qwen2.5:14b"
    fallback_model: str = "llama3"

    model_config = {"env_prefix": "OLLAMA_"}


class QdrantSettings(BaseSettings):
    host: str = "localhost"
    port: int = 6333
    collection: str = "rakuten_knowledge"

    model_config = {"env_prefix": "QDRANT_"}


class EmbeddingSettings(BaseSettings):
    model: str = "BAAI/bge-m3"

    model_config = {"env_prefix": "EMBEDDING_"}


class DatabaseSettings(BaseSettings):
    sqlite_db_path: str = "./chat_history.db"


class Settings(BaseSettings):
    atlassian: AtlassianSettings = AtlassianSettings()
    ollama: OllamaSettings = OllamaSettings()
    qdrant: QdrantSettings = QdrantSettings()
    embedding: EmbeddingSettings = EmbeddingSettings()
    database: DatabaseSettings = DatabaseSettings()


def get_settings() -> Settings:
    return Settings()
