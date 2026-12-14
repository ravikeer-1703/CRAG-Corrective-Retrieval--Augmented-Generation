from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_nvidia_ai_endpoints import NVIDIAEmbeddings
from dotenv import load_dotenv
load_dotenv()
import os


embedding_model = NVIDIAEmbeddings(
        model="nvidia/nemotron-3.5-embed-8b",
        api_key=os.getenv("NVIDIA_API_KEY"),
        dimensions = 1024,
        truncate="END")

docs_refine_model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")    
content_refiner_model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
final_text_generating_model =  ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", streaming=True)
