from functools import lru_cache
from .data_provider import DataProvider
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from ..config import *

class VectorStore_Provider:
  @staticmethod
  @lru_cache(maxsize=None)
  def get_vector_store():
    # Creating vector store with human readable text for similarity search
    # metadata holds symptom id as the system
    symptom_desc_df = DataProvider.load_human_readable_symptoms()
    text_splitter = RecursiveCharacterTextSplitter(
      chunk_size=chunk_size,
      chunk_overlap=chunk_overlap,
      length_function=len,
      is_separator_regex=False,
    )

    text =  [ (f"{row["Symptom"]} {row["HumanReadable"]}",row["Symptom"]) for _,row in symptom_desc_df.iterrows()]

    documents = text_splitter.create_documents([t[0]for t in text],metadatas=[{"key":t[1]} for t in text])
    embedding_creator = OpenAIEmbeddings(api_key=openai_api_key,model=embedding_model)
    vector_db = FAISS.from_documents(documents, embedding_creator,normalize_L2=True )
    return vector_db