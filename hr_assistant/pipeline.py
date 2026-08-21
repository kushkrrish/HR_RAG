

from hr_assistant import config
from hr_assistant.agent import create_hr_agent
from hr_assistant.doccument_loader import load_document
from hr_assistant.llm import get_llm
from hr_assistant.splitter import slpit_into_chunks
from hr_assistant.tools import create_search_tool
from hr_assistant.vector_store import (
   build_vector_store,
    get_retriever,
    load_vector_store,
    save_vector_store,
    vector_store_exists, 
)


def build_vector_store_for_document(file_path:str=config.DATA_FILE_PATH):
    """Load + split +embeded the document , resuing a save d index if it exist"""


    if vector_store_exists():
        vector_store=load_vector_store()
    else:
        document=load_document(file_path)
        chunks=slpit_into_chunks(document)
        vector_store=build_vector_store(chunks)
        save_vector_store(vector_store)
    return vector_store


def build_hr_assistant(file_path:str=config.DATA_FILE_PATH):

    vector_store=build_vector_store_for_document(file_path)
    retriever=get_retriever(vector_store)
    search_tool=create_search_tool(retriever)
    llm=get_llm()

    agent=create_hr_agent(llm,[search_tool])

    return agent


def ask(agent,question:str)->str:
    """ask question to agent and return answer"""
    response = agent.invoke({"messages":[{"role":"user",
                                          "content":question}]})
    return response["messages"][-1].content