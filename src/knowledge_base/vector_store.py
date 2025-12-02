"""Vector store implementation for knowledge base using ChromaDB."""
import logging
from typing import List, Optional, Dict, Any
from pathlib import Path

import chromadb
from chromadb.config import Settings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.schema import Document

logger = logging.getLogger(__name__)


class KnowledgeBase:
    """Knowledge base for storing and retrieving copywriting knowledge using RAG."""

    def __init__(self, persist_directory: str = "./data/chroma"):
        """Initialize the knowledge base.

        Args:
            persist_directory: Directory to persist ChromaDB data
        """
        self.persist_directory = persist_directory
        Path(persist_directory).mkdir(parents=True, exist_ok=True)

        # Initialize embeddings model
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"},
        )

        # Initialize ChromaDB
        self.vector_store = Chroma(
            collection_name="copywriting_knowledge",
            embedding_function=self.embeddings,
            persist_directory=persist_directory,
        )

        # Text splitter for chunking documents
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )

        logger.info(f"Knowledge base initialized at {persist_directory}")

    def add_text(
        self,
        text: str,
        metadata: Optional[Dict[str, Any]] = None,
        source: str = "manual_input",
    ) -> List[str]:
        """Add text to the knowledge base.

        Args:
            text: Text content to add
            metadata: Optional metadata for the text
            source: Source identifier for the text

        Returns:
            List of document IDs
        """
        if metadata is None:
            metadata = {}

        metadata["source"] = source

        # Split text into chunks
        chunks = self.text_splitter.split_text(text)

        # Create documents
        documents = [
            Document(page_content=chunk, metadata=metadata) for chunk in chunks
        ]

        # Add to vector store
        ids = self.vector_store.add_documents(documents)

        logger.info(f"Added {len(chunks)} chunks to knowledge base from {source}")
        return ids

    def add_document(
        self,
        file_path: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> List[str]:
        """Add a document file to the knowledge base.

        Args:
            file_path: Path to the document file
            metadata: Optional metadata for the document

        Returns:
            List of document IDs
        """
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        if metadata is None:
            metadata = {}

        metadata["filename"] = path.name
        metadata["file_type"] = path.suffix

        # Read file content based on type
        if path.suffix == ".txt":
            text = path.read_text(encoding="utf-8")
        elif path.suffix == ".md":
            text = path.read_text(encoding="utf-8")
        else:
            raise ValueError(f"Unsupported file type: {path.suffix}")

        return self.add_text(text, metadata=metadata, source=str(file_path))

    def search(
        self,
        query: str,
        k: int = 5,
        filter: Optional[Dict[str, Any]] = None,
    ) -> List[Document]:
        """Search for relevant documents in the knowledge base.

        Args:
            query: Search query
            k: Number of results to return
            filter: Optional metadata filter

        Returns:
            List of relevant documents
        """
        results = self.vector_store.similarity_search(
            query=query,
            k=k,
            filter=filter,
        )

        logger.info(f"Found {len(results)} results for query: {query[:50]}...")
        return results

    def search_with_scores(
        self,
        query: str,
        k: int = 5,
        filter: Optional[Dict[str, Any]] = None,
    ) -> List[tuple[Document, float]]:
        """Search with similarity scores.

        Args:
            query: Search query
            k: Number of results to return
            filter: Optional metadata filter

        Returns:
            List of (document, score) tuples
        """
        results = self.vector_store.similarity_search_with_score(
            query=query,
            k=k,
            filter=filter,
        )

        logger.info(f"Found {len(results)} results with scores for query: {query[:50]}...")
        return results

    def get_retriever(self, k: int = 5):
        """Get a retriever for the knowledge base.

        Args:
            k: Number of documents to retrieve

        Returns:
            Retriever instance
        """
        return self.vector_store.as_retriever(search_kwargs={"k": k})

    def delete_collection(self):
        """Delete the entire collection."""
        self.vector_store.delete_collection()
        logger.warning("Knowledge base collection deleted")

    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the knowledge base.

        Returns:
            Dictionary with collection statistics
        """
        try:
            collection = self.vector_store._collection
            count = collection.count()
            return {
                "total_documents": count,
                "collection_name": "copywriting_knowledge",
                "persist_directory": self.persist_directory,
            }
        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            return {
                "total_documents": 0,
                "collection_name": "copywriting_knowledge",
                "persist_directory": self.persist_directory,
                "error": str(e),
            }
