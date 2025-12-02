"""FastAPI application for the AI Copywriter Agent."""
import logging
from typing import List
from pathlib import Path

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from config.settings import settings
from ..agent import CopywriterAgent
from ..knowledge_base import KnowledgeBase
from ..memory import MemoryManager
from .models import (
    UserCreate,
    UserUpdate,
    UserResponse,
    ConversationCreate,
    ConversationResponse,
    GenerateRequest,
    GenerateResponse,
    AnalyzeRequest,
    AnalyzeResponse,
    ImproveRequest,
    ImproveResponse,
    AddKnowledgeRequest,
    AddKnowledgeResponse,
    SearchKnowledgeRequest,
    SearchKnowledgeResponse,
    TemplateListResponse,
    HealthResponse,
)

# Configure logging
logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Copywriter Agent",
    description="API for AI-powered copywriting with knowledge base and user context memory",
    version="1.0.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
knowledge_base: KnowledgeBase = None
memory_manager: MemoryManager = None
agent: CopywriterAgent = None


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    global knowledge_base, memory_manager, agent

    # Create data directory
    Path("./data").mkdir(exist_ok=True)

    # Initialize knowledge base
    knowledge_base = KnowledgeBase(persist_directory=settings.chroma_persist_dir)
    logger.info("Knowledge base initialized")

    # Initialize memory manager
    memory_manager = MemoryManager(database_url=settings.database_url)
    logger.info("Memory manager initialized")

    # Initialize agent
    api_key = (
        settings.anthropic_api_key
        if settings.llm_provider == "anthropic"
        else settings.openai_api_key
    )

    agent = CopywriterAgent(
        llm_provider=settings.llm_provider,
        model=settings.llm_model,
        api_key=api_key,
        temperature=settings.llm_temperature,
        max_tokens=settings.llm_max_tokens,
        knowledge_base=knowledge_base,
        memory_manager=memory_manager,
    )
    logger.info("Copywriter agent initialized")


@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint - health check."""
    return HealthResponse(status="healthy", version="1.0.0")


@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint."""
    return HealthResponse(status="healthy", version="1.0.0")


# User endpoints
@app.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate):
    """Create a new user."""
    try:
        db_user = memory_manager.create_user(
            user_id=user.user_id,
            name=user.name,
            email=user.email,
            preferences=user.preferences,
            brand_voice=user.brand_voice,
        )
        return UserResponse(
            user_id=db_user.user_id,
            name=db_user.name,
            email=db_user.email,
            preferences=db_user.preferences,
            brand_voice=db_user.brand_voice,
            created_at=db_user.created_at.isoformat(),
            updated_at=db_user.updated_at.isoformat(),
        )
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: str):
    """Get user by ID."""
    user = memory_manager.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return UserResponse(
        user_id=user.user_id,
        name=user.name,
        email=user.email,
        preferences=user.preferences,
        brand_voice=user.brand_voice,
        created_at=user.created_at.isoformat(),
        updated_at=user.updated_at.isoformat(),
    )


@app.patch("/users/{user_id}/preferences")
async def update_user_preferences(user_id: str, preferences: dict):
    """Update user preferences."""
    user = memory_manager.update_user_preferences(user_id, preferences)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {"message": "Preferences updated successfully"}


@app.patch("/users/{user_id}/brand-voice")
async def update_brand_voice(user_id: str, brand_voice: dict):
    """Update user's brand voice."""
    user = memory_manager.update_brand_voice(user_id, brand_voice)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {"message": "Brand voice updated successfully"}


# Conversation endpoints
@app.post(
    "/conversations",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_conversation(conversation: ConversationCreate):
    """Create a new conversation."""
    try:
        db_conversation = memory_manager.create_conversation(
            user_id=conversation.user_id,
            title=conversation.title,
            metadata=conversation.metadata,
        )
        return ConversationResponse(
            conversation_id=db_conversation.conversation_id,
            user_id=conversation.user_id,
            title=db_conversation.title,
            summary=db_conversation.summary,
            metadata=db_conversation.metadata,
            created_at=db_conversation.created_at.isoformat(),
            updated_at=db_conversation.updated_at.isoformat(),
        )
    except Exception as e:
        logger.error(f"Error creating conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/conversations/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(conversation_id: str):
    """Get conversation by ID."""
    conversation = memory_manager.get_conversation(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return ConversationResponse(
        conversation_id=conversation.conversation_id,
        user_id=str(conversation.user_id),
        title=conversation.title,
        summary=conversation.summary,
        metadata=conversation.metadata,
        created_at=conversation.created_at.isoformat(),
        updated_at=conversation.updated_at.isoformat(),
    )


@app.get("/users/{user_id}/conversations", response_model=List[ConversationResponse])
async def get_user_conversations(user_id: str, limit: int = 10):
    """Get conversations for a user."""
    conversations = memory_manager.get_user_conversations(user_id, limit=limit)

    return [
        ConversationResponse(
            conversation_id=conv.conversation_id,
            user_id=user_id,
            title=conv.title,
            summary=conv.summary,
            metadata=conv.metadata,
            created_at=conv.created_at.isoformat(),
            updated_at=conv.updated_at.isoformat(),
        )
        for conv in conversations
    ]


@app.get("/conversations/{conversation_id}/messages")
async def get_conversation_messages(conversation_id: str, limit: int = None):
    """Get messages from a conversation."""
    messages = memory_manager.get_conversation_messages(conversation_id, limit=limit)
    return [
        {
            "role": msg.role,
            "content": msg.content,
            "created_at": msg.created_at.isoformat(),
            "metadata": msg.metadata,
        }
        for msg in messages
    ]


# Generation endpoints
@app.post("/generate", response_model=GenerateResponse)
async def generate_copy(request: GenerateRequest):
    """Generate copywriting content."""
    try:
        content = agent.generate(
            prompt=request.prompt,
            user_id=request.user_id,
            conversation_id=request.conversation_id,
            template=request.template,
            use_knowledge_base=request.use_knowledge_base,
            save_to_memory=request.save_to_memory,
        )
        return GenerateResponse(content=content, template_used=request.template)
    except Exception as e:
        logger.error(f"Error generating copy: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze_copy(request: AnalyzeRequest):
    """Analyze a piece of copy."""
    try:
        result = agent.analyze_copy(request.copy)
        return AnalyzeResponse(**result)
    except Exception as e:
        logger.error(f"Error analyzing copy: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/improve", response_model=ImproveResponse)
async def improve_copy(request: ImproveRequest):
    """Improve existing copy."""
    try:
        improved = agent.improve_copy(request.copy, focus=request.focus)
        return ImproveResponse(improved_copy=improved)
    except Exception as e:
        logger.error(f"Error improving copy: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Knowledge base endpoints
@app.post("/knowledge", response_model=AddKnowledgeResponse)
async def add_knowledge(request: AddKnowledgeRequest):
    """Add text to the knowledge base."""
    try:
        ids = knowledge_base.add_text(
            text=request.text,
            metadata=request.metadata,
            source=request.source,
        )
        return AddKnowledgeResponse(
            success=True,
            document_ids=ids,
            message=f"Successfully added {len(ids)} chunks to knowledge base",
        )
    except Exception as e:
        logger.error(f"Error adding knowledge: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/knowledge/search", response_model=SearchKnowledgeResponse)
async def search_knowledge(request: SearchKnowledgeRequest):
    """Search the knowledge base."""
    try:
        docs = knowledge_base.search(query=request.query, k=request.k)
        results = [
            {
                "content": doc.page_content,
                "metadata": doc.metadata,
            }
            for doc in docs
        ]
        return SearchKnowledgeResponse(results=results)
    except Exception as e:
        logger.error(f"Error searching knowledge: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/knowledge/stats")
async def get_knowledge_stats():
    """Get knowledge base statistics."""
    try:
        stats = knowledge_base.get_collection_stats()
        return stats
    except Exception as e:
        logger.error(f"Error getting knowledge stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Template endpoints
@app.get("/templates", response_model=TemplateListResponse)
async def get_templates():
    """Get available copywriting templates."""
    templates = agent.get_available_templates()
    return TemplateListResponse(templates=templates)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload,
    )
