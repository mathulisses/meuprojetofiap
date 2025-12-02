"""Main copywriter agent implementation."""
import logging
from typing import List, Optional, Dict, Any

from langchain.schema import HumanMessage, AIMessage, SystemMessage
from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI

from ..knowledge_base import KnowledgeBase
from ..memory import MemoryManager
from .prompts import (
    SYSTEM_PROMPT,
    CONTEXT_PROMPT,
    BRAND_VOICE_PROMPT,
    PREFERENCES_PROMPT,
    COPYWRITING_TEMPLATES,
)

logger = logging.getLogger(__name__)


class CopywriterAgent:
    """AI Copywriter Agent with knowledge base and user context memory."""

    def __init__(
        self,
        llm_provider: str = "anthropic",
        model: str = "claude-3-5-sonnet-20241022",
        api_key: str = "",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        knowledge_base: Optional[KnowledgeBase] = None,
        memory_manager: Optional[MemoryManager] = None,
    ):
        """Initialize the copywriter agent.

        Args:
            llm_provider: LLM provider (anthropic or openai)
            model: Model name
            api_key: API key for the LLM provider
            temperature: Temperature for generation
            max_tokens: Maximum tokens to generate
            knowledge_base: Knowledge base instance
            memory_manager: Memory manager instance
        """
        self.llm_provider = llm_provider
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens

        # Initialize LLM
        if llm_provider == "anthropic":
            self.llm = ChatAnthropic(
                model=model,
                anthropic_api_key=api_key,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        elif llm_provider == "openai":
            self.llm = ChatOpenAI(
                model=model,
                openai_api_key=api_key,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {llm_provider}")

        # Initialize knowledge base and memory
        self.knowledge_base = knowledge_base
        self.memory_manager = memory_manager

        logger.info(f"Copywriter agent initialized with {llm_provider}/{model}")

    def _build_system_prompt(
        self,
        user_id: Optional[str] = None,
        query: Optional[str] = None,
        template: Optional[str] = None,
    ) -> str:
        """Build the system prompt with context.

        Args:
            user_id: User identifier for retrieving preferences
            query: Query for knowledge base retrieval
            template: Optional copywriting template to use

        Returns:
            Complete system prompt
        """
        context = ""
        brand_voice = ""
        preferences = ""

        # Add knowledge base context if available
        if self.knowledge_base and query:
            try:
                docs = self.knowledge_base.search(query, k=3)
                if docs:
                    knowledge = "\n\n".join([doc.page_content for doc in docs])
                    context = CONTEXT_PROMPT.format(knowledge=knowledge)
            except Exception as e:
                logger.error(f"Error retrieving knowledge: {e}")

        # Add user brand voice and preferences if available
        if self.memory_manager and user_id:
            try:
                user = self.memory_manager.get_user(user_id)
                if user:
                    if user.brand_voice:
                        brand_voice = BRAND_VOICE_PROMPT.format(
                            tone=user.brand_voice.get("tone", "Professional"),
                            style=user.brand_voice.get("style", "Conversacional"),
                            keywords=", ".join(user.brand_voice.get("keywords", [])),
                            avoid=", ".join(user.brand_voice.get("avoid", [])),
                        )

                    if user.preferences:
                        preferences = PREFERENCES_PROMPT.format(
                            target_audience=user.preferences.get("target_audience", "Geral"),
                            objectives=", ".join(user.preferences.get("objectives", ["Engajamento"])),
                            preferred_formats=", ".join(
                                user.preferences.get("preferred_formats", ["Social media"])
                            ),
                        )
            except Exception as e:
                logger.error(f"Error retrieving user data: {e}")

        # Add template if specified
        template_text = ""
        if template and template in COPYWRITING_TEMPLATES:
            template_text = f"\n\n## Framework a Usar:\n{COPYWRITING_TEMPLATES[template]}"

        return SYSTEM_PROMPT.format(
            context=context,
            brand_voice=brand_voice,
            preferences=preferences,
        ) + template_text

    def _format_messages(
        self,
        messages: List[Dict[str, str]],
    ) -> List:
        """Format messages for the LLM.

        Args:
            messages: List of message dictionaries

        Returns:
            Formatted messages
        """
        formatted = []
        for msg in messages:
            role = msg["role"]
            content = msg["content"]

            if role == "system":
                formatted.append(SystemMessage(content=content))
            elif role == "user":
                formatted.append(HumanMessage(content=content))
            elif role == "assistant":
                formatted.append(AIMessage(content=content))

        return formatted

    def generate(
        self,
        prompt: str,
        user_id: Optional[str] = None,
        conversation_id: Optional[str] = None,
        template: Optional[str] = None,
        use_knowledge_base: bool = True,
        save_to_memory: bool = True,
    ) -> str:
        """Generate copywriting content.

        Args:
            prompt: User prompt
            user_id: User identifier
            conversation_id: Conversation identifier
            template: Optional copywriting template to use
            use_knowledge_base: Whether to use knowledge base for RAG
            save_to_memory: Whether to save to conversation memory

        Returns:
            Generated content
        """
        # Build system prompt with context
        system_prompt = self._build_system_prompt(
            user_id=user_id,
            query=prompt if use_knowledge_base else None,
            template=template,
        )

        # Get conversation history if available
        history = []
        if conversation_id and self.memory_manager:
            try:
                history = self.memory_manager.get_conversation_history(
                    conversation_id, limit=10
                )
            except Exception as e:
                logger.error(f"Error retrieving conversation history: {e}")

        # Build messages
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(history)
        messages.append({"role": "user", "content": prompt})

        # Format for LLM
        formatted_messages = self._format_messages(messages)

        # Generate response
        try:
            response = self.llm.invoke(formatted_messages)
            content = response.content

            # Save to memory if requested
            if save_to_memory and conversation_id and self.memory_manager:
                try:
                    self.memory_manager.add_message(
                        conversation_id=conversation_id,
                        role="user",
                        content=prompt,
                    )
                    self.memory_manager.add_message(
                        conversation_id=conversation_id,
                        role="assistant",
                        content=content,
                    )
                except Exception as e:
                    logger.error(f"Error saving to memory: {e}")

            return content

        except Exception as e:
            logger.error(f"Error generating content: {e}")
            raise

    def generate_with_template(
        self,
        prompt: str,
        template: str,
        user_id: Optional[str] = None,
        conversation_id: Optional[str] = None,
    ) -> str:
        """Generate content using a specific copywriting template.

        Args:
            prompt: User prompt
            template: Template name (aida, pas, social_media, email, landing_page)
            user_id: User identifier
            conversation_id: Conversation identifier

        Returns:
            Generated content
        """
        if template not in COPYWRITING_TEMPLATES:
            raise ValueError(
                f"Unknown template: {template}. "
                f"Available: {list(COPYWRITING_TEMPLATES.keys())}"
            )

        return self.generate(
            prompt=prompt,
            user_id=user_id,
            conversation_id=conversation_id,
            template=template,
        )

    def analyze_copy(self, copy: str) -> Dict[str, Any]:
        """Analyze a piece of copy and provide feedback.

        Args:
            copy: Copy to analyze

        Returns:
            Analysis results
        """
        analysis_prompt = f"""Analise a seguinte copy e forneça feedback detalhado:

Copy:
{copy}

Forneça análise sobre:
1. Estrutura e organização
2. Clareza da mensagem
3. Persuasão e gatilhos mentais usados
4. Call-to-action (se houver)
5. Tom e voz
6. Sugestões de melhoria

Seja específico e construtivo."""

        try:
            messages = [
                SystemMessage(content="Você é um especialista em análise de copywriting."),
                HumanMessage(content=analysis_prompt),
            ]
            response = self.llm.invoke(messages)
            return {
                "success": True,
                "analysis": response.content,
            }
        except Exception as e:
            logger.error(f"Error analyzing copy: {e}")
            return {
                "success": False,
                "error": str(e),
            }

    def improve_copy(self, copy: str, focus: Optional[str] = None) -> str:
        """Improve an existing piece of copy.

        Args:
            copy: Copy to improve
            focus: Optional focus area (e.g., "CTA", "headline", "clarity")

        Returns:
            Improved copy
        """
        focus_text = f"\nFoque especialmente em: {focus}" if focus else ""

        improvement_prompt = f"""Melhore a seguinte copy mantendo a essência da mensagem:{focus_text}

Copy original:
{copy}

Forneça uma versão melhorada."""

        try:
            messages = [
                SystemMessage(content="Você é um especialista em copywriting."),
                HumanMessage(content=improvement_prompt),
            ]
            response = self.llm.invoke(messages)
            return response.content
        except Exception as e:
            logger.error(f"Error improving copy: {e}")
            raise

    def get_available_templates(self) -> List[str]:
        """Get list of available copywriting templates.

        Returns:
            List of template names
        """
        return list(COPYWRITING_TEMPLATES.keys())
