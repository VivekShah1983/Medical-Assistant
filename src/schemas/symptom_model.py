from pydantic import BaseModel, Field
class NormalizedSymptoms(BaseModel):
    """Dictionary mapping user-given symptoms to the most relevant normalized symptom."""
    # Arbitrary dict with string keys (user symptoms) and string values (normalized)
    normalized_mapping: dict[str, str] = Field(..., description="Key-value pairs of user symptom to selected normalized symptom")