"""Setup script for AI Copywriter Agent."""
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="ai-copywriter-agent",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="AI Copywriter Agent with knowledge base and user context memory",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/ai-copywriter-agent",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.9",
    install_requires=[
        "langchain>=0.1.0",
        "langchain-anthropic>=0.1.1",
        "langchain-openai>=0.0.5",
        "langgraph>=0.0.20",
        "chromadb>=0.4.22",
        "sentence-transformers>=2.3.1",
        "sqlalchemy>=2.0.25",
        "fastapi>=0.109.0",
        "uvicorn[standard]>=0.27.0",
        "typer>=0.9.0",
        "rich>=13.7.0",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "copywriter=cli:app",
        ],
    },
)
