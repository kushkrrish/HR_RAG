from langchain.tools import tool

from hr_assistant.logger import get_logger

logger = get_logger(__name__)
def create_search_tool(retriever):


    @tool
    def search_hr_policy(ques:str)->str:
        """Searches the HR policy document for relevant information based on the provided question."""
        logger.info("search_hr_policy called with query: %s", ques)
        matching_chunks=retriever.invoke(ques)
        logger.info("Found %d matching chunk(s)", len(matching_chunks))
        return "\n".join([chunk.page_content for chunk in matching_chunks])
    return search_hr_policy