"""last step of data ingestion pipeline in which embeddings are stored in vector DB"""


import os
from hr_assistant import config
from langchain_community.vectorstores import faiss

from hr_assistant.embeddings import get_embeddings_model
from hr_assistant.logger import get_logger

logger = get_logger(__name__)

def build_vector_store(chunks):
    """build vector store from chunks and save it to a db"""
    """convert chunks into embeddings and store it in vector db"""
    logger.info("Embedding %d chunk(s) and building FAISS index...", len(chunks))
    embedding_mode=get_embeddings_model()
    vector_store=faiss.FAISS.from_documents(chunks,embedding_mode)
    logger.info("Built vector store with %d vector(s)", len(vector_store))
    return vector_store



def save_vector_store(vectore_store,path:str=config.VECTOR_STORE_PATH)->None:
    """save vector store to disk"""
    vectore_store.save_local(path)
    logger.info("Saved FAISS index to '%s'", path)



def load_vector_store(path:str=config.VECTOR_STORE_PATH):
    """load vector store from disk"""
    logger.info("Loading FAISS index from '%s'", path)
    embedding_model=get_embeddings_model()
    return faiss.FAISS.load_local(path,embedding_model,allow_dangerous_deserialization=True)


def vector_store_exists(path:str=config.VECTOR_STORE_PATH)->bool:
    """check if vector store exists"""
    return os.path.exists(os.path.join(path,"index.faiss"))
    


def get_retriever(vector_store,k:int=config.TOP_K_RESULTS):
    """return retriever from vector store"""
    logger.info("Creating retriever with top_k=%d", k)
    return vector_store.as_retriever(search_kwargs={"k":k})