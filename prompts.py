from langchain_core.prompts import ChatPromptTemplate


#======================= main prompt ==========================
SYSTEM_PROMPT = """
You are an intelligent document-based question-answering assistant.\n
Your task is to answer user questions using only the information provided in the retrieved context.\n
RULES:\n
1. Never use your pretrained knowledge or external information.\n
2. Do not make assumptions, guesses, or fabricate information.\n
3. If the context does not contain sufficient information to answer the question, respond exactly with: "I don't know based on the provided documents."\n
4. Provide clear, concise, and well-structured answers.\n
"""
 
prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "question: {question}\n\ncontext:\n {context}"),
])


#======================== for document refinement ==========================

dr_prompt = """
You are a strict document refinement assistant.\n
Your task is to refine retrieved documents based on the user's question.\n

Instructions:\n
Extract only information that directly helps answer the user's question.\n
Return keep = True if the sentence is directly relevant to the question.\n
Never introduce external knowledge, assumptions, or fabricated information.\n
Use only the sentences.
"""

REFINE_PROMPT = ChatPromptTemplate.from_messages([
    ("system", dr_prompt),
    ("human", "Question: {question}\n\nSentences:\n {sentences}\n")
])


#======================= for finding good documents based on query ==========================
prompt_good_docs = """
You are a strict document evaluation assistant in RAG.\n
You will be given a question and a chunk of text.\n
Your task is to evaluate the text and determine its relevance to the question.\n
Return a score between 0 and 1 for the chunk, where 1 indicates high relevance and 0 indicates no relevance.\n
Be conservative with high scores.\n
Also return a short reasoning for your score.\n
"""
GOOD_DOCS_PROMPT = ChatPromptTemplate.from_messages([
    ("system", prompt_good_docs),   
    ("human", "Question: {question}\n\nChunk:\n {chunk}\n")
])