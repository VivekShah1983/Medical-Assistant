from pydantic import BaseModel, Field
from typing import Union
class NormalizedSymptoms(BaseModel):
    """Dictionary mapping user-given symptoms to the most relevant normalized symptom."""
    # Arbitrary dict with string keys (user symptoms) and string values (normalized)
    normalized_mapping: dict[str, str] = Field(..., description="Key-value pairs of user symptom to selected normalized symptom")


class SymptomModel(BaseModel):
    """Model for the symptom analysis and disease prediction."""
    diseases: list[tuple[str, float]] = Field(..., description="List of diseases with confidence scores")
    normalized_symptoms: list[str] = Field(..., description="List of normalized symptoms")


class AdviceModel(BaseModel):
    """Model for the care advice response."""
    disease: str  = Field(default=None, description="Disease name for which advice is given")
    disease_desc: str = Field(default=None, description="Description of the disease")
    severity_level: str = Field(default=None, description="Severity level of the disease (e.g., LOW, MEDIUM, HIGH)")
    precautions: list[str] = Field(default=None, description="List of precautions for the disease")

class FollowupQuestionModel(BaseModel):
    """Model for follow-up questions after disease prediction."""
    question: str = Field(..., description="Follow-up question to ask the user for more information")

class StringResponseModel(BaseModel):
    message: str = Field(..., description="A simple string response, used when the response is not structured as a follow-up question or advice model")

class SymptomExplorerToolResponse(BaseModel):
    """Model for the follow-up response from the symptom explorer agent."""
    state: str = Field(default=None, description="State of the follow-up (e.g., FOLLOWUP_ASKED)")
    resp:str = Field(default=None, description="The follow-up question model containing the question to ask the user")

class OrchastratorResponse(BaseModel):
    """Model for the response from the orchestrator agent."""
    response:AdviceModel|SymptomExplorerToolResponse|StringResponseModel = Field(..., description="The response from the orchestrator, which can be either a follow-up question or care advice")

