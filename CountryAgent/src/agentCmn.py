from typing import TypedDict, List, Optional
from pydantic import BaseModel, Field

class AgentState(TypedDict):
    """
    Agent State dict representing what data gets passed between nodes.
    """
    user_id: str
    question: str
    country: Optional[str]
    fields_of_interest: Optional[List[str]]
    api_data: Optional[dict]
    answer: Optional[str]
    error: Optional[str]
    is_hallucinated: Optional[bool]
    web_context: Optional[str]

class IntentExtraction(BaseModel):
    """
    Schema for parsing user intent using LLM structured output.
    """
    country: Optional[str] = Field(description="The name of the country the user is asking about (e.g., 'Germany', 'Brazil')")
    fields_of_interest: List[str] = Field(description="The specific data fields the user wants to know about the country, e.g., 'population', 'capital'")
    is_country_related: bool = Field(description="Boolean indicating whether the question is actually about a country")
