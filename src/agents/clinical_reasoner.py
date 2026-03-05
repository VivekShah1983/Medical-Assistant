# Disease_diagnosis_agent
from src.providers import LLM_Provider, VectorStore_Provider, DataProvider
from langchain_core.messages import HumanMessage
from langchain.agents import create_agent
from src.prompts import get_symptoms_normalizer_prompt
from src.schemas import NormalizedSymptoms
import json
from src.config import *

class Clinical_Reasoner_Agent:
  def __init__(self):
    self.existing_symptoms_map={}
    self.llm = LLM_Provider.get_llm()
    self.agent = create_agent(self.llm,
                                        system_prompt=get_symptoms_normalizer_prompt(),
                                        response_format=NormalizedSymptoms  # Enforces dict output
)

  def invoke(self,symptoms:list[str]):
      # Check which are not part of exising symptoms list
      new_symptoms = [ symptom.lower() for symptom in symptoms if self.existing_symptoms_map.get(symptom,None) is None ]

      # If not find normalized symptoms for them
      if(len(new_symptoms)>0):
        new_symptoms_map = self.find_normalized_symptoms(new_symptoms)
        for new_s in new_symptoms_map:
          self.existing_symptoms_map[new_s] = new_symptoms_map[new_s]

          # some times in next iterations lls returns the normalized symptoms directly
          # below entry is added to handle this case
          self.existing_symptoms_map[new_symptoms_map[new_s]]=new_symptoms_map[new_s]

      # Find disease based on final list
      scored_diseases = self.predict_disease(self.existing_symptoms_map.values())
      ret= {"diseases":scored_diseases,"normalized_symptoms":self.existing_symptoms_map.values()}
      return ret

  def find_normalized_symptoms(self,symptoms:list[str]):
      # for each user given symptom
      # if the symptom's similarity is above threshold then take that value and avoid llm call
      # else pass the top k similar symptoms to llm to find close matched symptoms
      matching_symptoms = {}
      not_matching_symptoms= {}
      for s in symptoms:
        result=VectorStore_Provider.get_vector_store().similarity_search_with_relevance_scores(s,k=top_k_for_similarity_search)
        most_matching=[]
        if(len(result)>0):
          most_matching = [res[0].metadata["key"] for res in result if res[1] > disease_highly_likely_score]
          if(len(most_matching)>0):
            matching_symptoms[s]=most_matching[0]
          else:
            not_matching_symptoms[s]= [res[0].metadata["key"] for res in result]

      symptom_finder_resp = self.agent.invoke({"messages":[HumanMessage(content=json.dumps(not_matching_symptoms))]})

      normalized_mapping = symptom_finder_resp["structured_response"].normalized_mapping
      for mapping in normalized_mapping:
        matching_symptoms[mapping]=normalized_mapping[mapping]
      return matching_symptoms

  def predict_disease(self,symptoms:list[str]):
    # Disease scoring
    # disease score = current symptoms / total symptoms for that disease in database
    # if it is 0.8 to 1 then highly likely
    # if it is less than disease_probability_threshold then ignore those disease
    # meaning if score is 0.1, 0.2 then remove from the list
    symptoms = list(set(symptoms))
    matching_diseases_symptoms_map = {}
    diseaseToSymptoms = DataProvider.get_disease_to_symptoms_map()
    for symp in symptoms:
      for disease in diseaseToSymptoms:
        if(symp in diseaseToSymptoms[disease]):
          symptom_set = matching_diseases_symptoms_map.get(disease,set())
          symptom_set.add(symp)
          matching_diseases_symptoms_map[disease]=symptom_set

    scores=[]
    for k in matching_diseases_symptoms_map:
      total_symptoms_for_disease = len(diseaseToSymptoms[k])
      matching_symptoms_for_disease = len(matching_diseases_symptoms_map[k])
      scores.append((k, round(matching_symptoms_for_disease/total_symptoms_for_disease,2)))

    scores.sort(key=lambda x:x[1],reverse=True)

    if(scores[0][1] == 1):
      return [{"disease":scores[0][0],"score":scores[0][1]}]

    final_diseases= [{"disease":s[0],"score":s[1]} for s in scores if s[1]>=0.8]
    if(len(final_diseases)>0):
      return final_diseases

    final_diseases= [{"disease":s[0],"score":s[1]} for s in scores if s[1]>=disease_probability_threshold]
    return final_diseases

  def clear_chat(self,thread_id:str):
    self.existing_symptoms_map={}