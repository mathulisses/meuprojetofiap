"""Pydantic models for API requests and responses."""
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


# User models
class UserCreate(BaseModel):
    user_id: str = Field(..., description="Unique user identifier")
    name: Optional[str] = Field(None, description="User's name")
    email: Optional[str] = Field(None, description="User's email")
    preferences: Optional[Dict[str, Any]] = Field(default={}, description="User preferences")
    brand_voice: Optional[Dict[str, Any]] = Field(default={}, description="Brand voice guidelines")


class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    preferences: Optional[Dict[str, Any]] = None
    brand_voice: Optional[Dict[str, Any]] = None


class UserResponse(BaseModel):
    user_id: str
    name: Optional[str]
    email: Optional[str]
    preferences: Dict[str, Any]
    brand_voice: Dict[str, Any]
    created_at: str
    updated_at: str


# Conversation models
class ConversationCreate(BaseModel):
    user_id: str = Field(..., description="User identifier")
    title: Optional[str] = Field(None, description="Conversation title")
    metadata: Optional[Dict[str, Any]] = Field(default={}, description="Additional metadata")


class ConversationResponse(BaseModel):
    conversation_id: str
    user_id: str
    title: Optional[str]
    summary: Optional[str]
    metadata: Dict[str, Any]
    created_at: str
    updated_at: str


# Generation models
class GenerateRequest(BaseModel):
    prompt: str = Field(..., description="Generation prompt")
    user_id: Optional[str] = Field(None, description="User identifier")
    conversation_id: Optional[str] = Field(None, description="Conversation identifier")
    template: Optional[str] = Field(None, description="Copywriting template to use")
    use_knowledge_base: bool = Field(default=True, description="Use knowledge base for RAG")
    save_to_memory: bool = Field(default=True, description="Save to conversation memory")


class GenerateResponse(BaseModel):
    content: str = Field(..., description="Generated content")
    template_used: Optional[str] = Field(None, description="Template that was used")


# Analysis models
class AnalyzeRequest(BaseModel):
    copy: str = Field(..., description="Copy to analyze")


class AnalyzeResponse(BaseModel):
    success: bool
    analysis: Optional[str] = None
    error: Optional[str] = None


# Improvement models
class ImproveRequest(BaseModel):
    copy: str = Field(..., description="Copy to improve")
    focus: Optional[str] = Field(None, description="Focus area for improvement")


class ImproveResponse(BaseModel):
    improved_copy: str


# Knowledge base models
class AddKnowledgeRequest(BaseModel):
    text: str = Field(..., description="Text to add to knowledge base")
    metadata: Optional[Dict[str, Any]] = Field(default={}, description="Metadata for the text")
    source: str = Field(default="api", description="Source identifier")


class AddKnowledgeResponse(BaseModel):
    success: bool
    document_ids: List[str]
    message: str


class SearchKnowledgeRequest(BaseModel):
    query: str = Field(..., description="Search query")
    k: int = Field(default=5, description="Number of results")


class SearchKnowledgeResponse(BaseModel):
    results: List[Dict[str, Any]]


# Template models
class TemplateListResponse(BaseModel):
    templates: List[str]


# Health check
class HealthResponse(BaseModel):
    status: str
    version: str
