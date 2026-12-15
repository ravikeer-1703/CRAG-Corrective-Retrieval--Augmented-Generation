from SRC.RAG.models import state
from SRC.RAG.docs_retriever import retriever



def retrieves_docs(state: state) -> state:
    """
    Retrieves relevant documents based on the given question.
    Args:
        question (str): The input question for which documents are sought.
    Returns:
        state: A TypedDict containing the retrieved documents.
    """
    # Retrieve relevant documents based on the query
    docs = retriever.invoke(state['question'])
    return {'docs': docs}