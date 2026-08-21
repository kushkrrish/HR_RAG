from langchain.tools import tool


def create_search_tool(retriever):


    @tool
    def search_hr_policy(ques:str)->str:
        """Searches the HR policy document for relevant information based on the provided question."""
        matching_chunks=retriever.invoke(ques)
        return "\n".join([chunk.page_content for chunk in matching_chunks])
    return search_hr_policy