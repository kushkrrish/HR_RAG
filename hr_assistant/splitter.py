"""contain logic to conver big data into chunks"""


from langchain_text_splitters import RecursiveCharacterTextSplitter
from hr_assistant import config
from hr_assistant.logger import get_logger

logger = get_logger(__name__)
def slpit_into_chunks(documents):
    """ splict documents in small chunk"""
    text_splitter=RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP
    )

    chunks = text_splitter.split_documents(documents)
    logger.info("Split document(s) into %d chunk(s)", len(chunks))
    return chunks

