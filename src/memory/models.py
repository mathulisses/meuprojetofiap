"""Database models for memory and user context."""
from datetime import datetime
from typing import Optional
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    JSON,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker

Base = declarative_base()


class User(Base):
    """User model for storing user information and preferences."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=True)
    email = Column(String, nullable=True)

    # User preferences and context
    preferences = Column(JSON, default={})  # Tone, style, target audience, etc.
    brand_voice = Column(JSON, default={})  # Brand voice guidelines
    metadata = Column(JSON, default={})  # Additional user metadata

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    conversations = relationship("Conversation", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(user_id='{self.user_id}', name='{self.name}')>"


class Conversation(Base):
    """Conversation model for storing conversation sessions."""

    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(String, unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    title = Column(String, nullable=True)
    summary = Column(Text, nullable=True)
    metadata = Column(JSON, default={})  # Project context, campaign details, etc.

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Conversation(conversation_id='{self.conversation_id}', title='{self.title}')>"


class Message(Base):
    """Message model for storing individual messages in conversations."""

    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=False)

    role = Column(String, nullable=False)  # 'user', 'assistant', 'system'
    content = Column(Text, nullable=False)

    # Additional context
    metadata = Column(JSON, default={})  # Token count, model used, etc.

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    conversation = relationship("Conversation", back_populates="messages")

    def __repr__(self):
        return f"<Message(role='{self.role}', content='{self.content[:50]}...')>"


def init_db(database_url: str):
    """Initialize the database.

    Args:
        database_url: Database connection URL
    """
    engine = create_engine(database_url)
    Base.metadata.create_all(bind=engine)
    return engine


def get_session_maker(database_url: str):
    """Get a session maker for the database.

    Args:
        database_url: Database connection URL

    Returns:
        Session maker
    """
    engine = init_db(database_url)
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)
