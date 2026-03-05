from langchain_openai import ChatOpenAI
from ..config import *
# LLM Provider
class LLM_Provider:
  @staticmethod
  def get_llm():
    model = ChatOpenAI(model=openai_model, api_key=openai_api_key,temperature=tempreture)
    return model
