# Data Visualization
from .data_provider import DataProvider
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

class DataVisualizer:

  @staticmethod
  def symptom_severity():
    symptom_severity_df = DataProvider.load_symptom_severity()
    symptom_severity_df = symptom_severity_df.sort_values(by="weight",ascending=False)
    plt.figure(figsize=(20,20))
    ax = sns.barplot(y="Symptom",x="weight",data=symptom_severity_df[0:symptom_severity_df.shape[0]])
    plt.xlabel("Weights")
    plt.ylabel("Symptoms")
    plt.title("Symptom Severity Visualization")
    ax.xaxis.tick_top()
    ax.xaxis.set_label_position("top")
    plt.tight_layout()
    plt.show()

  @staticmethod
  def disease_freq_per_symptom():
    symptomToDiseases = DataProvider.get_symptom_to_diseases_map()
    df = pd.DataFrame([ {"symptom":s,"disease":len(symptomToDiseases[s])} for s in symptomToDiseases])
    df = df.sort_values(by="disease",ascending=False)
    plt.figure(figsize=(10,20))
    ax = sns.barplot(x="disease",y="symptom",data=df)
    ax.xaxis.tick_top()
    ax.xaxis.set_label_position("top")
    plt.tight_layout()
    plt.xlabel("Diseases")
    plt.ylabel("Symptoms")
    plt.title("Disease frequency per symptom")
    plt.show()
