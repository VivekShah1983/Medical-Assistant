import os
from dotenv import load_dotenv

load_dotenv()  # load all variables from .env

# Now read environment variables safely
openai_api_key = os.getenv("OPENAI_API_KEY")
langsmith_tracing = os.getenv("LANGSMITH_TRACING_V2", "false")  # default value if not set

chunk_size=50
chunk_overlap=20
embedding_model="text-embedding-3-large"
openai_model="gpt-5-nano"
tempreture=0
dataset_csv_path="C:\\Vivek\\IK\\Medical-Assistant\\data\\dataset.csv"
symptom_desc_csv_path="C:\\Vivek\\IK\Medical-Assistant\\data\\symptom_Description.csv"
symptom_precaution_csv_path="C:\\Vivek\\IK\\Medical-Assistant\\data\\symptom_precaution.csv"
symptom_severity_csv_path="C:\\Vivek\\IK\\Medical-Assistant\\data\\Symptom-severity.csv"
human_readable_symptoms_xls_path="C:\\Vivek\\IK\\Medical-Assistant\\data\\symptom_desc.xlsx"
disease_probability_threshold=0.10
disease_highly_likely_score=0.8
top_k_for_similarity_search=10
agent_recursion_limit=1000
list_of_critical_symptoms = ["coma","chest_pain","altered_sensorium","weakness_of_one_body_side","breathlessness","high_fever"]
no_of_symptom_cols_in_data=18