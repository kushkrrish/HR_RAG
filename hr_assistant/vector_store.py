"""last step of data ingestion pipeline in which embeddings are stored in vector DB"""


import os
from hr_assistant import config
from langchain_community.vectorstores import faiss

from hr_assistant.embeddings import get_embeddings_model

def build_vector_store(chunks):
    """build vector store from chunks and save it to a db"""
    """convert chunks into embeddings and store it in vector db"""
    embedding_mode=get_embeddings_model()
    return faiss.FAISS.from_documents(chunks,embedding_mode)



def save_vector_store(vectore_store,path:str=config.VECTOR_STORE_PATH)->None:
    """save vector store to disk"""
    vectore_store.save_local(path)



def load_vector_store(path:str=config.VECTOR_STORE_PATH):
    """load vector store from disk"""
    embedding_model=get_embeddings_model()
    return faiss.FAISS.load_local(path,embedding_model,allow_dangerous_deserialization=True)


def vector_store_exists(path:str=config.VECTOR_STORE_PATH)->bool:
    """check if vector store exists"""
    return os.path.exists(os.path.join(path,"index.faiss"))
    


def get_retriever(vector_store,k:int=config.TOP_K_RESULTS):
    """return retriever from vector store"""
    return vector_store.as_retriever(search_kwargs={"k":k})