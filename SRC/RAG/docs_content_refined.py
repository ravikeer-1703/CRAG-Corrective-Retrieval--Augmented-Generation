from SRC.RAG.models import KeepOrDrop, state
from SRC.RAG.prompts import CONTENT_REFINE_PROMPT
from SRC.RAG.llm_models import content_refiner_model
from typing import List
from nltk.tokenize import sent_tokenize
# nltk.download("punkt")


# Chain for filtering sentences based on relevance to the question
filter_chain = CONTENT_REFINE_PROMPT | content_refiner_model.with_structured_output(KeepOrDrop)  

def refined_context(state: state) -> state:
    question = state['question']
    good_docs = state.get("good_docs", [])
    web_docs = state.get("web_docs", [])
    good_web_docs = state.get("good_web_docs", [])

    if state["verdict"] == "CORRECT":
        context = "\n\n".join([doc.page_content for doc in good_docs])
    elif state["verdict"] == "INCORRECT":
        context = "\n\n".join([doc.page_content for doc in web_docs])
    else:
        context = "\n\n".join([doc.page_content for doc in good_web_docs])

    sentences = sent_tokenize(context)
    batch_size = 5
    sentence_batches = [sentences[i:i + batch_size] for i in range(0, len(sentences), batch_size)]

    kept: List[str] = []
    for batches in sentence_batches:
        result = filter_chain.invoke({"question": question, "sentences": "\n".join(batches)})
        if result.keep:
            kept.extend(batches) 
            
    refined_context = "\n\n".join(kept)

    if not refined_context.strip():
        return {"strips": [], "kept_strips": [], "refined_context": ""}

    return {'strips': sentences, 'kept_strips': kept, 'refined_context': refined_context}
