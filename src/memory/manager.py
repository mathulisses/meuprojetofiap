"""Memory manager for handling user context and conversation history."""
import logging
from datetime import datetime
from typing import List, Optional, Dict, Any
from uuid import uuid4

from sqlalchemy.orm import Session

from .models import User, Conversation, Message, get_session_maker

logger = logging.getLogger(__name__)


class MemoryManager:
    """Manager for user memory and conversation history."""

    def __init__(self, database_url: str = "sqlite:///./data/copywriter_agent.db"):
        """Initialize the memory manager.

        Args:
            database_url: Database connection URL
        """
        self.SessionMaker = get_session_maker(database_url)
        logger.info(f"Memory manager initialized with database: {database_url}")

    def _get_session(self) -> Session:
        """Get a database session.

        Returns:
            Database session
        """
        return self.SessionMaker()

    # User Management
    def create_user(
        self,
        user_id: str,
        name: Optional[str] = None,
        email: Optional[str] = None,
        preferences: Optional[Dict[str, Any]] = None,
        brand_voice: Optional[Dict[str, Any]] = None,
    ) -> User:
        """Create a new user.

        Args:
            user_id: Unique user identifier
            name: User's name
            email: User's email
            preferences: User preferences
            brand_voice: Brand voice guidelines

        Returns:
            Created user
        """
        session = self._get_session()
        try:
            user = User(
                user_id=user_id,
                name=name,
                email=email,
                preferences=preferences or {},
                brand_voice=brand_voice or {},
            )
            session.add(user)
            session.commit()
            session.refresh(user)
            logger.info(f"Created user: {user_id}")
            return user
        finally:
            session.close()

    def get_user(self, user_id: str) -> Optional[User]:
        """Get a user by ID.

        Args:
            user_id: User identifier

        Returns:
            User or None if not found
        """
        session = self._get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            return user
        finally:
            session.close()

    def get_or_create_user(self, user_id: str, **kwargs) -> User:
        """Get or create a user.

        Args:
            user_id: User identifier
            **kwargs: Additional user attributes

        Returns:
            User
        """
        user = self.get_user(user_id)
        if user is None:
            user = self.create_user(user_id, **kwargs)
        return user

    def update_user_preferences(
        self,
        user_id: str,
        preferences: Dict[str, Any],
    ) -> User:
        """Update user preferences.

        Args:
            user_id: User identifier
            preferences: New preferences to merge with existing

        Returns:
            Updated user
        """
        session = self._get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            if user:
                user.preferences.update(preferences)
                user.updated_at = datetime.utcnow()
                session.commit()
                session.refresh(user)
                logger.info(f"Updated preferences for user: {user_id}")
            return user
        finally:
            session.close()

    def update_brand_voice(
        self,
        user_id: str,
        brand_voice: Dict[str, Any],
    ) -> User:
        """Update user's brand voice.

        Args:
            user_id: User identifier
            brand_voice: Brand voice guidelines

        Returns:
            Updated user
        """
        session = self._get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            if user:
                user.brand_voice.update(brand_voice)
                user.updated_at = datetime.utcnow()
                session.commit()
                session.refresh(user)
                logger.info(f"Updated brand voice for user: {user_id}")
            return user
        finally:
            session.close()

    # Conversation Management
    def create_conversation(
        self,
        user_id: str,
        title: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Conversation:
        """Create a new conversation.

        Args:
            user_id: User identifier
            title: Conversation title
            metadata: Additional metadata

        Returns:
            Created conversation
        """
        session = self._get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            if not user:
                raise ValueError(f"User not found: {user_id}")

            conversation = Conversation(
                conversation_id=str(uuid4()),
                user_id=user.id,
                title=title,
                metadata=metadata or {},
            )
            session.add(conversation)
            session.commit()
            session.refresh(conversation)
            logger.info(f"Created conversation: {conversation.conversation_id}")
            return conversation
        finally:
            session.close()

    def get_conversation(self, conversation_id: str) -> Optional[Conversation]:
        """Get a conversation by ID.

        Args:
            conversation_id: Conversation identifier

        Returns:
            Conversation or None if not found
        """
        session = self._get_session()
        try:
            conversation = (
                session.query(Conversation)
                .filter(Conversation.conversation_id == conversation_id)
                .first()
            )
            return conversation
        finally:
            session.close()

    def get_user_conversations(
        self,
        user_id: str,
        limit: int = 10,
    ) -> List[Conversation]:
        """Get conversations for a user.

        Args:
            user_id: User identifier
            limit: Maximum number of conversations to return

        Returns:
            List of conversations
        """
        session = self._get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            if not user:
                return []

            conversations = (
                session.query(Conversation)
                .filter(Conversation.user_id == user.id)
                .order_by(Conversation.updated_at.desc())
                .limit(limit)
                .all()
            )
            return conversations
        finally:
            session.close()

    # Message Management
    def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Message:
        """Add a message to a conversation.

        Args:
            conversation_id: Conversation identifier
            role: Message role (user, assistant, system)
            content: Message content
            metadata: Additional metadata

        Returns:
            Created message
        """
        session = self._get_session()
        try:
            conversation = (
                session.query(Conversation)
                .filter(Conversation.conversation_id == conversation_id)
                .first()
            )
            if not conversation:
                raise ValueError(f"Conversation not found: {conversation_id}")

            message = Message(
                conversation_id=conversation.id,
                role=role,
                content=content,
                metadata=metadata or {},
            )
            session.add(message)

            # Update conversation timestamp
            conversation.updated_at = datetime.utcnow()

            session.commit()
            session.refresh(message)
            return message
        finally:
            session.close()

    def get_conversation_messages(
        self,
        conversation_id: str,
        limit: Optional[int] = None,
    ) -> List[Message]:
        """Get messages from a conversation.

        Args:
            conversation_id: Conversation identifier
            limit: Maximum number of messages to return

        Returns:
            List of messages
        """
        session = self._get_session()
        try:
            conversation = (
                session.query(Conversation)
                .filter(Conversation.conversation_id == conversation_id)
                .first()
            )
            if not conversation:
                return []

            query = (
                session.query(Message)
                .filter(Message.conversation_id == conversation.id)
                .order_by(Message.created_at.asc())
            )

            if limit:
                query = query.limit(limit)

            messages = query.all()
            return messages
        finally:
            session.close()

    def get_conversation_history(
        self,
        conversation_id: str,
        limit: Optional[int] = None,
    ) -> List[Dict[str, str]]:
        """Get conversation history in chat format.

        Args:
            conversation_id: Conversation identifier
            limit: Maximum number of messages to return

        Returns:
            List of message dictionaries with 'role' and 'content'
        """
        messages = self.get_conversation_messages(conversation_id, limit)
        return [{"role": msg.role, "content": msg.content} for msg in messages]
