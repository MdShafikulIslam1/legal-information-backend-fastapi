from pydantic import BaseModel, Field
from typing import Optional, List, Dict

# pydantic model for request body
class ChatRequest(BaseModel):
    msg: str = Field(..., min_length=1, max_length=1000, example="which services are available?", description="The user's message to the chatbot")
    namespace: Optional[str] = Field(default="support-information", example="general", description="The namespace to use for the vector store")
    top_k: Optional[int] = Field(default=3, ge=1, le=10, description="Number of retrieved documents")
    
class ChatResponse(BaseModel):
    answer: str
    sources: Optional[List[Dict]] = None
    retrieval_time_ms: Optional[float] = None