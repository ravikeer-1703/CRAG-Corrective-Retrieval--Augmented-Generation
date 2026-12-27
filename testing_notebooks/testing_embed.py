from SRC.RAG.llm_models import embedding_model

# Test document embedding
documents = [
    "LSTM is a type of recurrent neural network.",
    "Machine learning enables computers to learn from data."
]

doc_vectors = embedding_model.embed_documents(documents)

# Test query embedding
query_vector = embedding_model.embed_query("What is LSTM?")

print("Number of document vectors:", len(doc_vectors))
print("Document vector dimensions:", len(doc_vectors[0]))
print("Query vector dimensions:", len(query_vector))

print("Gemini embeddings working successfully!")