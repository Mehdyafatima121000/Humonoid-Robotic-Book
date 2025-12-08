import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.document_loaders import DirectoryLoader, UnstructuredMarkdownLoader

# 1. Define paths
DOCS_PATH = "D:\\Ai projects\\AGENTIA PROJECTS\\Thursday class assignments\\physical-ai-book\\my-docs\\docs"
VECTOR_STORE_PATH = "../vector_store"

def ingest_data():
    # 2. Load documents
    # Using UnstructuredMarkdownLoader for better markdown parsing
    loader = DirectoryLoader(DOCS_PATH, glob="**/*.md", loader_cls=UnstructuredMarkdownLoader)
    documents = loader.load()
    print(f"Loaded {len(documents)} documents.")

    # 3. Split documents into chunks
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    texts = text_splitter.split_documents(documents)
    print(f"Split into {len(texts)} chunks.")

    # 4. Create embeddings
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

    # 5. Create and save the vector store
    if not os.path.exists(VECTOR_STORE_PATH):
        os.makedirs(VECTOR_STORE_PATH)

    db = FAISS.from_documents(texts, embeddings)
    db.save_local(os.path.join(VECTOR_STORE_PATH, "faiss_index"))
    print("Vector store created and saved.")

if __name__ == "__main__":
    ingest_data()
