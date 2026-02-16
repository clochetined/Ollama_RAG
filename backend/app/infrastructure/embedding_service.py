from llama_index.embeddings.huggingface import HuggingFaceEmbedding

from app.config import EmbeddingSettings


def create_embedding_model(settings: EmbeddingSettings) -> HuggingFaceEmbedding:
    return HuggingFaceEmbedding(model_name=settings.model)
