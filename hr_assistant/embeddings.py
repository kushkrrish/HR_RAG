"""3 step of data ingestion pipeline in ehich create embeddings of chunks"""

from hr_assistant import config
from langchain_community.embeddings import JinaEmbeddings


def get_embeddings_model():
    """return embeddings model """
    return JinaEmbeddings(model_name=config.EMBEDDING_MODEL_NAME)