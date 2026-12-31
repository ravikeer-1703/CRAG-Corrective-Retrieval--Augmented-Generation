from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_groq import ChatGroq
from langchain_core.embeddings import Embeddings
import time 
from dotenv import load_dotenv
load_dotenv()
import os


gemini_embeddings = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001",
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        max_retries=6
        )

# handling api call in batches:
class RateLimitedGeminiEmbeddings(Embeddings):
    def __init__(self, embeddings, batch_size=10, delay=1.5):
        self.embeddings = embeddings
        self.batch_size = batch_size
        self.delay = delay

    def embed_documents(self, texts):
        all_embeddings = []
        for start in range(0, len(texts), self.batch_size):
            batch = texts[start:start + self.batch_size]
            for attempt in range(5):
                try:
                    result = self.embeddings.embed_documents(batch, batch_size=len(batch))
                    all_embeddings.extend(result)
                    break

                except Exception as e:
                    if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                        wait_time = 40 * (attempt + 1)
                        print(f"Gemini rate limit reached. Waiting {wait_time}s...")
                        time.sleep(wait_time)
                    else:
                        raise
            else:
                raise RuntimeError("Gemini embedding failed after multiple retries.")

            if start + self.batch_size < len(texts):
                time.sleep(self.delay)
        return all_embeddings

    def embed_query(self, text):
        return self.embeddings.embed_query(text)


embedding_model = RateLimitedGeminiEmbeddings(gemini_embeddings, batch_size=10, delay=1.5)
docs_refine_model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")    
final_text_generating_model = ChatGroq(model="qwen/qwen3.8-27b", streaming=True)
content_refiner_model =  ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", streaming=True)

# final_text_generating_model =  ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", streaming=True)
# content_refiner_model = ChatGroq(model="gemini-3.5-flash-lite")
