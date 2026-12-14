from typing import TypedDict, List
from langchain_core.documents import Document
from pydantic import BaseModel

# main state
class state(TypedDict):
    question: str
    docs: List[Document]
    
    strips: List[str]  # List of stripped strings from the documents
    kept_strips: List[str]  # List of kept stripped strings after filtering
    refined_context: str  #  refined stripped strings after further processing(join of kept_strips)

    good_docs: List[Document]  # List of good documents after filtering
    verdict: List[float]  # List of scores for the good documents
    reasons: str  # Reasoning for the selection of good documents
    web_docs: List[Document]
    good_web_docs = List[Document]
    answer: str 

# document refinement output model
class KeepOrDrop(BaseModel):
    keep: bool

# fetching good documents output model
class GoodDocsOutput(BaseModel):
    scores: List[float]
    reasons: str