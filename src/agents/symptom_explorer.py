from src.schemas.symptom_model import FollowupQuestionModel

from ..providers.data_provider import DataProvider
from ..providers.llm_provider import LLM_Provider
from src.config import *

class Symptom_Explorer_Agent:
  
  def __init__(self):
    self.default_question = "Can you give some more symptoms, which can help me diagnose well?"
    self.previous_question = None
    self.llm = LLM_Provider.get_llm()

  def invoke(self,diseases:list[any],normalized_symptoms:list[str]):
    print("vivek-input for symptom explorer",diseases,normalized_symptoms )
    # Get top 3 disease with highest confidence
    symptom_desc_df = DataProvider.load_human_readable_symptoms()
    top_3_diseases = sorted(diseases,key=lambda x: (-x['score'], x['disease']))[:3]
    ret_str=None
    if(len(top_3_diseases)>0):
      # Get symptoms which user has not given yet and those are most likely based on the top diseases identified
      missing_symptoms=[]
      for d in top_3_diseases:
        print("vivek-disease in symptom explorer",d)
        all_missing_symptoms = self.get_missing_symptoms(d["disease"],normalized_symptoms)
        if len(all_missing_symptoms)> 0:
          mis_symp = all_missing_symptoms.pop()
        print("vivek-missing symptom in symptom explorer",mis_symp)
        symp = symptom_desc_df.loc[symptom_desc_df["Symptom"]==mis_symp,"HumanReadable"].iloc[0]
        missing_symptoms.append(symp)

      # Build follow up questions using missing symptoms and return
      # remove duplicates from missing symptoms
      missing_symptoms = list(set(missing_symptoms))
      if(len(missing_symptoms)==1):
        missing_symptoms_to_words = [ s for s in missing_symptoms]
        last_symp = missing_symptoms_to_words.pop()
        ret_str = "Do you have any symptoms like " + last_symp + "?"
        # if(ret_str != self.previous_questions):
        #   self.previous_questions = ret_str
        #   return FollowupQuestionModel(question=ret_str)
        # else
      else:
        missing_symptoms_to_words = [ s for s in missing_symptoms]
        last_symp = missing_symptoms_to_words.pop()
        ret_str= "Do you have any symptoms like " + " or ".join(missing_symptoms_to_words)+" or " + last_symp + "?"
        # return FollowupQuestionModel(question=ret_str)
    # else:
    print("Vivek -Return string value", ret_str,self.previous_question)
    if ret_str is not None and ret_str != self.previous_question:
      self.previous_question = ret_str
      print("Vivek-setting previous question")
      return FollowupQuestionModel(question=ret_str)
    else:
      return FollowupQuestionModel(question=self.default_question)    

  def get_missing_symptoms(self,disease:str, present_symptoms:list[str]):
   diseaseToSymptoms = DataProvider.get_disease_to_symptoms_map()
   #  Missing symptoms = all the symptoms of the disease - user's specified symptoms
   symptoms_of_disease = diseaseToSymptoms[disease]
   return symptoms_of_disease - set(present_symptoms)
  
  def clear_chat(self,thread_id:str):
    self.previous_question=None
