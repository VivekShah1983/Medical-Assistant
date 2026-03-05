import pandas as pd
from functools import lru_cache
from ..config import *

import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import os

print("data file path", os.path.join(
    os.path.dirname(__file__),  # current file directory
     human_readable_symptoms_xls_path
))
print("path exists",os.path.join(
    os.path.dirname(__file__),  # current file directory
human_readable_symptoms_xls_path
))


# DataProvider, static class it will provide load dataset
class DataProvider:

  @staticmethod
  def __data_cleaning(df:pd.DataFrame)->pd.DataFrame:
    "common data cleaning for all the external data"
    df_updated = df.apply(lambda col: col.str.strip()
                                         .str.replace(r"\s*_\s*", "_", regex=True)
                                         if col.dtype in ["object","str"] else col)
    if df_updated.duplicated().any():
      df_updated= df_updated.drop_duplicates()

    return df_updated

  @staticmethod
  @lru_cache(maxsize=None)
  def load_dataset():
    "Loads dataset"
    try:
      dataset_df = pd.read_csv(dataset_csv_path)
      dataset_df = DataProvider.__data_cleaning(dataset_df)

      return dataset_df
    except Exception as e:
      raise Exception("Dataset load error") from e

  @staticmethod
  @lru_cache(maxsize=None)
  def load_symptom_description():
    "Loads dataset"
    try:
      disease_desc_df = pd.read_csv(symptom_desc_csv_path)
      disease_desc_df = DataProvider.__data_cleaning(disease_desc_df)

      return disease_desc_df
    except Exception as e:
      raise Exception("Data load error") from e

  @staticmethod
  @lru_cache(maxsize=None)
  def load_symptom_precaution():
    "Loads dataset"
    try:
      disease_precaution_df = pd.read_csv(symptom_precaution_csv_path)
      disease_precaution_df = DataProvider.__data_cleaning(disease_precaution_df)
      disease_precaution_df = disease_precaution_df.apply(lambda x: x.str.strip().str.capitalize(),axis=1)
      return disease_precaution_df
    except Exception as e:
      raise Exception("Data load error") from e

  @staticmethod
  @lru_cache(maxsize=None)
  def load_symptom_severity():
    "Loads dataset"
    try:
      symptom_severity_df = pd.read_csv(symptom_severity_csv_path)
      symptom_severity_df = DataProvider.__data_cleaning(symptom_severity_df)

      return symptom_severity_df
    except Exception as e:
      raise Exception("Data load error") from e

  @staticmethod
  @lru_cache(maxsize=None)
  def load_human_readable_symptoms():
    "Loads dataset"
    try:
      symptom_desc_df = pd.read_excel(human_readable_symptoms_xls_path)
      symptom_desc_df = DataProvider.__data_cleaning(symptom_desc_df)

      return symptom_desc_df
    except Exception as e:
      raise Exception("Data load error") from e

  @staticmethod
  @lru_cache(maxsize=None)
  def get_disease_to_symptoms_map():
    """It returns a dictionay which gives a list of  symtomps for each disease"""
    diseaseToSymptoms={}
    dataset_df = DataProvider.load_dataset()

    for i,row in dataset_df.iterrows():
      if(diseaseToSymptoms.get(row["Disease"]) is None):

        symptoms=set()
        for j in range(1,18):
          symptom_val = row[f"Symptom_{j}"]
          if(pd.notna(symptom_val)):
            symptoms.add(symptom_val)

        diseaseToSymptoms[(row["Disease"])] = symptoms

      else:
        symptoms = diseaseToSymptoms.get(row["Disease"])
        for j in range(1,no_of_symptom_cols_in_data):
          symptom_val = row[f"Symptom_{j}"]
          if(pd.notna(symptom_val)):
            symptoms.add(row[f"Symptom_{j}"])
    return diseaseToSymptoms


  @staticmethod
  @lru_cache(maxsize=None)
  def get_unique_symptoms_list():
    """It returns a unique symptom list"""
    dataset_df = DataProvider.load_dataset()

    allUniqueSymptoms=set()
    for i,row in dataset_df.iterrows():
      for j in range(1,no_of_symptom_cols_in_data):
        symptom_val = row[f"Symptom_{j}"]
        if(pd.notna(symptom_val)):
          allUniqueSymptoms.add(row[f"Symptom_{j}"])

    return allUniqueSymptoms

  @staticmethod
  @lru_cache(maxsize=None)
  def get_symptom_desc_text():
    """It gives human readable symptom description to communicate with user and also for vector db similarity search"""
    symptom_desc_df = DataProvider.load_human_readable_symptoms()
    desc=[]
    for _,row in symptom_desc_df.iterrows():
      desc.append((f"{row["Symptom"]} {row["HumanReadable"]}",row["Symptom"]))
    return desc



  @staticmethod
  @lru_cache(maxsize=None)
  def get_symptom_to_diseases_map():
    """It returns a dictionary for each symptom a list of diseases"""
    diseaseToSymptoms = DataProvider.get_disease_to_symptoms_map()

    symptomToDiseases={}
    for disease in diseaseToSymptoms:

      symptoms = diseaseToSymptoms[disease]
      for symptom in symptoms:
          if(symptomToDiseases.get(symptom) is None):
            diseases = set()
            diseases.add(disease)
            symptomToDiseases[symptom]=diseases
          else:
            diseases =symptomToDiseases[symptom]
            diseases.add(disease)
    return symptomToDiseases