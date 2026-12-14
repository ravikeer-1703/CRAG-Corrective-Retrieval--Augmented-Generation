from models import GoodDocsOutput, state
from prompts import DOCS_REFINE_PROMPT
from typing import List
from langchain_core.documents import Document
from llm_models import docs_refine_model
import os

from dotenv import load_dotenv
load_dotenv()

# documents selectin threshold limits
lower_threshold = float(os.getenv("lower_threshold"))
upper_threshold = float(os.getenv("upper_threshold"))



# Chain for evaluating documents based on relevance to the question
docs_refine_chain = DOCS_REFINE_PROMPT | docs_refine_model.with_structured_output(GoodDocsOutput)  

def refined_good_docs(state: state) -> state:
    question = state['question']
    docs = state["docs"]

    good_docs: List[Document] = []
    scores: List[float] = []
    reasons: List[str] = []

     # Handle empty retrieval
    if not docs:
        return {
            "good_docs": [],
            "verdict": "INCORRECT",
            "reasons": "No documents were retrieved."
        }

    docs_chunk = "\n\n".join(
           f""" 
           document_index: {i}
           content: {doc.page_content}
           """
           for i , doc in enumerate(docs)
    )

    # LLM call
    result = docs_refine_chain.invoke({"question": question, "chunk": docs_chunk})
    scores = result.scores
    reasons = result.reasons

      # Validate model output
    if len(scores) != len(docs):
        raise ValueError(
            f"Mismatch: Retrieved {len(docs)} documents, "
            f"but received {len(scores)} relevance scores."
        )
    
    # for CORRECT case we will refine only the docs which have score > lower_threshold
    for score, doc in zip(scores, docs):
        if score > lower_threshold:
            good_docs.append(doc)


    #1. If any document has a score above the upper threshold, return CORRECT with the good documents.     
    if any(s >= upper_threshold for s in scores):
        return {
            'good_docs': good_docs,
            'verdict': "CORRECT",
            'reasons': reasons}
    
    #2. If all documents have scores below the lower threshold, return INCORRECT.
    if all(s < lower_threshold for s in scores):
        return {
            'good_docs': [],
            'verdict': "INCORRECT",
            'reasons': reasons}
    
    #3. If some documents have scores above the lower threshold but none exceed the upper threshold, return AMBIGUOUS.
    return {
            'good_docs': good_docs,
            'verdict': "AMBIGUOUS",
            'reasons': reasons}