from src.schemas.symptom_model import AdviceModel

from ..providers.data_provider import DataProvider
import pandas as pd
from ..config import *
# Final_Description_Precautions_Agent
class Care_Advisor_Agent:

  def invoke(self,disease:str,present_symptoms:list[str])->AdviceModel:
    precautions_result = DataProvider.load_symptom_precaution()
    disease_desc_df = DataProvider.load_symptom_description()
    severity_level = self.assess_risk(present_symptoms)
    disease_desc = disease_desc_df.loc[disease_desc_df["Disease"] == disease.strip(),"Description"].iloc[0]

    precautions=[]
    if not precautions_result.empty:
          row = precautions_result.iloc[0]
          for col in precautions_result.columns:
              if col.startswith("Precaution") and pd.notna(row[col]):
                  precautions.append(row[col])
    # resp= self.agent.invoke({"messages":[HumanMessage(content=",".join(precautions))]})
    return AdviceModel(disease=disease,disease_desc=disease_desc,severity_level=severity_level,precautions=precautions)

  def assess_risk(self,present_symptoms:list[str]):
    # Get severity info from data frame
    symptom_severity_df = DataProvider.load_symptom_severity()

    # critical symptoms
    critical_symptoms=list_of_critical_symptoms
    dfs = symptom_severity_df[symptom_severity_df["Symptom"].isin(present_symptoms)]
    total = dfs["weight"].sum()
    max_w = dfs["weight"].max()

    # If any of the present symptom is part of critical symptom then mark severity as HIGH
    if any(s in critical_symptoms for s in present_symptoms):
        return "HIGH"

    # If the disease is not critical then based on total severity and max severity
    # marked as HIGH
    if total > 25 or max_w >= 7:
        return "HIGH"
    # Mark severity low based on total and max
    if total >= 12 or max_w >= 5:
        return "MEDIUM"
    return "LOW"