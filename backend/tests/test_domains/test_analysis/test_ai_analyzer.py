import json

import pytest

from app.domains.analysis.ai_analyzer import AIAnalyzer


class MockContentsService:
    def __init__(self, contents=None):
        self._contents = contents or {}

    async def get_file_tree(self, owner, name, branch="main"):
        return []

    async def read_file(self, owner, name, path, branch="main"):
        return self._contents.get(path)

    async def find_files(self, owner, name, patterns, branch="main"):
        return []


def make_blob(path: str, size: int = 1000) -> dict:
    return {"path": path, "type": "blob", "size": size}


@pytest.mark.asyncio
async def test_ai_analyzer_no_ai_components():
    """Given a repo with no AI/ML deps, When analyze, Then has_ai_components is False."""
    tree = [make_blob("README.md"), make_blob("src/main.py")]

    analyzer = AIAnalyzer(MockContentsService())
    result = await analyzer.analyze("owner", "repo", "main", tree)

    assert result["has_ai_components"] is False
    assert result["frameworks"] == []
    assert result["capabilities"] == []
    assert result["ai_readiness_score"] == 0


@pytest.mark.asyncio
async def test_ai_analyzer_detects_llm_deps_from_package_json():
    """Given package.json with OpenAI, When analyze, Then detects LLM integration."""
    pkg = json.dumps({
        "dependencies": {
            "openai": "^4.0.0",
            "langchain": "^0.1.0",
        }
    })
    contents = {"package.json": pkg}
    tree = [make_blob("package.json")]

    analyzer = AIAnalyzer(MockContentsService(contents))
    result = await analyzer.analyze("owner", "repo", "main", tree)

    assert result["has_ai_components"] is True
    assert any(f["name"] == "OpenAI" for f in result["frameworks"])
    assert any(f["name"] == "LangChain" for f in result["frameworks"])
    assert "LLM Integration" in result["capabilities"]


@pytest.mark.asyncio
async def test_ai_analyzer_detects_python_ai_deps():
    """Given requirements.txt with AI/ML packages, When analyze, Then detects them."""
    contents = {
        "requirements.txt": "torch==2.0.1\ntransformers==4.30.0\nchromadb==0.4.0\nsentence-transformers==2.2.0",
    }
    tree = [make_blob("requirements.txt")]

    analyzer = AIAnalyzer(MockContentsService(contents))
    result = await analyzer.analyze("owner", "repo", "main", tree)

    assert result["has_ai_components"] is True
    assert any(f["name"] == "PyTorch" for f in result["frameworks"])
    assert any(f["name"] == "HuggingFace Transformers" for f in result["frameworks"])
    assert any(f["name"] == "ChromaDB" for f in result["frameworks"])
    assert any(f["name"] == "Sentence Transformers" for f in result["frameworks"])


@pytest.mark.asyncio
async def test_ai_analyzer_detects_rag_patterns():
    """Given source code with RAG patterns, When analyze, Then detects them."""
    contents = {
        "src/rag.py": """
from langchain.document_loaders import TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma
from langchain.chains import RetrievalQA

loader = TextLoader("data.txt")
docs = loader.load()
splitter = RecursiveCharacterTextSplitter()
chunks = splitter.split_documents(docs)
embeddings = OpenAIEmbeddings()
vectorstore = Chroma.from_documents(chunks, embeddings)
qa = RetrievalQA.from_chain_type(llm=llm, retriever=vectorstore.as_retriever())
""",
    }
    tree = [make_blob("src/rag.py", 2000)]

    analyzer = AIAnalyzer(MockContentsService(contents))
    result = await analyzer.analyze("owner", "repo", "main", tree)

    assert result["has_ai_components"] is True
    patterns = result["source_patterns"]
    assert patterns["total_matches"] > 0
    categories = patterns["categories"]
    assert len(categories["rag_patterns"]) > 0
    assert "RAG Implementation" in result["capabilities"]


@pytest.mark.asyncio
async def test_ai_analyzer_detects_agent_patterns():
    """Given source code with agent patterns, When analyze, Then detects them."""
    contents = {
        "src/agent.py": """
from langchain.agents import create_react_agent, AgentExecutor
from langchain.tools import Tool

tools = [Tool(name="search", func=search_function)]
agent = create_react_agent(llm, tools)
executor = AgentExecutor(agent=agent, tools=tools)
""",
    }
    tree = [make_blob("src/agent.py", 1500)]

    analyzer = AIAnalyzer(MockContentsService(contents))
    result = await analyzer.analyze("owner", "repo", "main", tree)

    patterns = result["source_patterns"]
    assert patterns["total_matches"] > 0
    assert len(patterns["categories"]["agent_patterns"]) > 0
    assert "Agent Implementation" in result["capabilities"]


@pytest.mark.asyncio
async def test_ai_analyzer_detects_model_files():
    """Given repo with model files, When analyze, Then reports them."""
    tree = [
        make_blob("models/model.pt", 50000000),
        make_blob("models/embedding.bin", 100000000),
        make_blob("README.md"),
    ]

    analyzer = AIAnalyzer(MockContentsService())
    result = await analyzer.analyze("owner", "repo", "main", tree)

    assert result["model_files"]["count"] == 2
    assert result["ai_readiness_score"] > 0


@pytest.mark.asyncio
async def test_ai_analyzer_full_ai_project():
    """Given a comprehensive AI project, When analyze, Then detects all capabilities."""
    pkg = json.dumps({
        "dependencies": {
            "openai": "^4.0.0",
            "langchain": "^0.1.0",
            "chromadb": "^0.4.0",
            "tiktoken": "^0.5.0",
        }
    })
    contents = {
        "package.json": pkg,
        "src/rag.py": """
from langchain.document_loaders import TextLoader
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma
from langchain.chains import RetrievalQA
""",
        "src/prompt.py": """
from langchain import PromptTemplate

template = PromptTemplate.from_template("Answer: {question}")
""",
    }
    tree = [
        make_blob("package.json"),
        make_blob("src/rag.py", 2000),
        make_blob("src/prompt.py", 1000),
        make_blob("models/model.pt", 50000000),
    ]

    analyzer = AIAnalyzer(MockContentsService(contents))
    result = await analyzer.analyze("owner", "repo", "main", tree)

    assert result["has_ai_components"] is True
    assert len(result["frameworks"]) >= 3
    assert "LLM Integration" in result["capabilities"]
    assert "RAG Implementation" in result["capabilities"]
    assert "Prompt Engineering" in result["capabilities"]
    assert result["ai_readiness_score"] >= 50


@pytest.mark.asyncio
async def test_ai_analyzer_empty_repo():
    """Given an empty tree, When analyze, Then returns defaults without error."""
    analyzer = AIAnalyzer(MockContentsService())
    result = await analyzer.analyze("owner", "repo", "main", [])

    assert result["has_ai_components"] is False
    assert result["frameworks"] == []
    assert result["ai_readiness_score"] == 0
