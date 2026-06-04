import json
import re
from typing import Any

from app.domains.github.contents_service import GitHubContentsService

# AI/ML dependency patterns
AI_FRAMEWORKS: dict[str, dict[str, Any]] = {
    "langchain": {"category": "agent_framework", "name": "LangChain", "type": "framework"},
    "langchain-core": {"category": "agent_framework", "name": "LangChain Core", "type": "framework"},
    "langgraph": {"category": "agent_framework", "name": "LangGraph", "type": "framework"},
    "langsmith": {"category": "agent_framework", "name": "LangSmith", "type": "framework"},
    "crewai": {"category": "agent_framework", "name": "CrewAI", "type": "framework"},
    "autogen": {"category": "agent_framework", "name": "AutoGen", "type": "framework"},
    "semantic-kernel": {"category": "agent_framework", "name": "Semantic Kernel", "type": "framework"},
    "pydantic-ai": {"category": "agent_framework", "name": "Pydantic AI", "type": "framework"},
    "openai-agents": {"category": "agent_framework", "name": "OpenAI Agents SDK", "type": "framework"},
    "llamaindex": {"category": "rag_framework", "name": "LlamaIndex", "type": "framework"},
    "haystack": {"category": "rag_framework", "name": "Haystack", "type": "framework"},
    "chromadb": {"category": "vector_db", "name": "ChromaDB", "type": "vector_db"},
    "pinecone": {"category": "vector_db", "name": "Pinecone", "type": "vector_db"},
    "weaviate-client": {"category": "vector_db", "name": "Weaviate", "type": "vector_db"},
    "qdrant-client": {"category": "vector_db", "name": "Qdrant", "type": "vector_db"},
    "milvus": {"category": "vector_db", "name": "Milvus", "type": "vector_db"},
    "pymilvus": {"category": "vector_db", "name": "Milvus", "type": "vector_db"},
    "faiss": {"category": "vector_db", "name": "FAISS", "type": "vector_db"},
    "faiss-cpu": {"category": "vector_db", "name": "FAISS (CPU)", "type": "vector_db"},
    "faiss-gpu": {"category": "vector_db", "name": "FAISS (GPU)", "type": "vector_db"},
    "redis": {"category": "vector_db", "name": "Redis (Vector DB)", "type": "vector_db"},
    "pgvector": {"category": "vector_db", "name": "pgvector", "type": "vector_db"},
    "openai": {"category": "llm", "name": "OpenAI", "type": "llm_provider"},
    "anthropic": {"category": "llm", "name": "Anthropic", "type": "llm_provider"},
    "@anthropic-ai/sdk": {"category": "llm", "name": "Anthropic SDK", "type": "llm_provider"},
    "cohere": {"category": "llm", "name": "Cohere", "type": "llm_provider"},
    "google-generativeai": {"category": "llm", "name": "Google Gemini", "type": "llm_provider"},
    "@google/generative-ai": {"category": "llm", "name": "Google Gemini", "type": "llm_provider"},
    "google-cloud-aiplatform": {"category": "llm", "name": "Vertex AI", "type": "llm_provider"},
    "huggingface-hub": {"category": "llm", "name": "HuggingFace Hub", "type": "llm_provider"},
    "transformers": {"category": "llm", "name": "HuggingFace Transformers", "type": "llm_provider"},
    "sentence-transformers": {"category": "embedding", "name": "Sentence Transformers", "type": "embedding"},
    "tiktoken": {"category": "tokenizer", "name": "tiktoken", "type": "tokenizer"},
    "torch": {"category": "ml_framework", "name": "PyTorch", "type": "ml_framework"},
    "tensorflow": {"category": "ml_framework", "name": "TensorFlow", "type": "ml_framework"},
    "scikit-learn": {"category": "ml_framework", "name": "scikit-learn", "type": "ml_framework"},
    "ollama": {"category": "llm", "name": "Ollama", "type": "llm_provider"},
    "mistralai": {"category": "llm", "name": "Mistral AI", "type": "llm_provider"},
    "together": {"category": "llm", "name": "Together AI", "type": "llm_provider"},
    "groq": {"category": "llm", "name": "Groq", "type": "llm_provider"},
    "vllm": {"category": "llm", "name": "vLLM", "type": "llm_provider"},
    "xinference": {"category": "llm", "name": "Xinference", "type": "llm_provider"},
}

# Source code patterns for AI/ML detection
AI_CODE_PATTERNS: dict[str, list[dict[str, Any]]] = {
    "rag_patterns": [
        {"pattern": re.compile(r"document_loader|DocumentLoader|DirectoryLoader"), "name": "Document Loader"},
        {"pattern": re.compile(r"text_splitter|CharacterTextSplitter|RecursiveCharacterTextSplitter"), "name": "Text Splitter"},
        {"pattern": re.compile(r"embedding|Embeddings|OpenAIEmbeddings|HuggingFaceEmbeddings"), "name": "Embeddings"},
        {"pattern": re.compile(r"vector_store|VectorStore|vectorstore|from_documents|add_documents"), "name": "Vector Store"},
        {"pattern": re.compile(r"retriever|Retriever|as_retriever|similarity_search"), "name": "Retriever"},
        {"pattern": re.compile(r"rerank|CrossEncoder|Rerank"), "name": "Reranking"},
    ],
    "prompt_patterns": [
        {"pattern": re.compile(r"PromptTemplate|ChatPromptTemplate|SystemMessagePromptTemplate"), "name": "Prompt Template"},
        {"pattern": re.compile(r"few_shot|FewShotPromptTemplate"), "name": "Few-Shot Learning"},
        {"pattern": re.compile(r"system_message|system_prompt|SystemMessage"), "name": "System Prompts"},
        {"pattern": re.compile(r"output_parser|OutputParser|PydanticOutputParser"), "name": "Output Parser"},
    ],
    "agent_patterns": [
        {"pattern": re.compile(r"AgentExecutor|create_agent|AgentType"), "name": "Agent Framework"},
        {"pattern": re.compile(r"tool\s*=|@tool|Tool\("), "name": "Tool Definition"},
        {"pattern": re.compile(r"function_calling|function_call|tool_choice"), "name": "Function Calling"},
        {"pattern": re.compile(r"create_react_agent|ReAct"), "name": "ReAct Agent"},
    ],
    "ml_patterns": [
        {"pattern": re.compile(r"model\.(train|fit|predict|save|load)\s*\("), "name": "ML Training/Prediction"},
        {"pattern": re.compile(r"torch\.(nn|optim|utils|save|load)"), "name": "PyTorch Usage"},
        {"pattern": re.compile(r"tf\.(keras|data|train|saved_model)"), "name": "TensorFlow Usage"},
    ],
}

# File patterns that indicate AI/ML projects
AI_FILE_INDICATORS: dict[str, str] = {
    "Dockerfile": "Docker",
    "requirements.txt": "Python Dependencies",
    "pyproject.toml": "Python Project",
    "setup.py": "Python Package",
    "poetry.lock": "Poetry",
    "Makefile": "Make",
    "Dockerfile.gpu": "GPU Docker",
    "Dockerfile.cuda": "CUDA Docker",
    "environment.yml": "Conda Environment",
    "environment.yaml": "Conda Environment",
    ".devcontainer/devcontainer.json": "Dev Container",
}

# Model/config file extensions
MODEL_FILE_EXTS = {".pt", ".pth", ".bin", ".onnx", ".gguf", ".ggml", ".safetensors", ".pkl", ".joblib"}
CONFIG_FILE_EXTS = {".yaml", ".yml", ".toml", ".json", ".cfg"}


class AIAnalyzer:
    """Analyzes a repository for AI/ML patterns and capabilities."""

    def __init__(self, contents_service: GitHubContentsService | None = None):
        self._contents = contents_service

    async def analyze(
        self, owner: str, name: str, branch: str, tree: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """Detect AI/ML patterns in the repository."""
        blobs = [b for b in tree if b.get("type") == "blob"]
        paths = {b.get("path", "") for b in blobs}

        # Scan dependencies in config files
        dependencies = await self._scan_dependencies(owner, name, branch, paths)

        # Scan source code for AI patterns
        source_patterns = await self._scan_source_patterns(owner, name, branch, blobs)

        # Detect model files and AI config
        model_files = self._detect_model_files(blobs)
        ai_config = self._detect_ai_config(paths)

        # Summarize findings
        frameworks_found = self._summarize_frameworks(dependencies)
        capabilities = self._compute_capabilities(frameworks_found, source_patterns)

        return {
            "has_ai_components": len(frameworks_found) > 0 or source_patterns["total_matches"] > 0,
            "frameworks": frameworks_found,
            "source_patterns": source_patterns,
            "dependencies": dependencies,
            "model_files": model_files,
            "ai_config": ai_config,
            "capabilities": capabilities,
            "ai_readiness_score": self._compute_ai_score(
                frameworks_count=len(frameworks_found),
                pattern_count=source_patterns["total_matches"],
                has_model_files=len(model_files["files"]) > 0,
                has_config=ai_config["has_ai_config"],
            ),
        }

    async def _scan_dependencies(
        self, owner: str, name: str, branch: str, paths: set[str]
    ) -> dict[str, list[dict[str, Any]]]:
        """Scan dependency files for AI/ML packages."""
        result: dict[str, list[dict[str, Any]]] = {
            "frameworks": [],
            "llm_providers": [],
            "vector_dbs": [],
            "ml_frameworks": [],
        }

        if not self._contents:
            return result

        # Check package.json
        if "package.json" in paths:
            content = await self._contents.read_file(owner, name, "package.json", branch)
            if content:
                self._scan_npm_deps(content, result)

        # Check requirements.txt
        if "requirements.txt" in paths:
            content = await self._contents.read_file(owner, name, "requirements.txt", branch)
            if content:
                self._scan_pip_deps(content, result)

        # Check pyproject.toml
        if "pyproject.toml" in paths:
            content = await self._contents.read_file(owner, name, "pyproject.toml", branch)
            if content:
                self._scan_pip_deps(content, result)

        return result

    def _scan_npm_deps(self, content: str, result: dict[str, list[dict[str, Any]]]) -> None:
        """Scan package.json for AI/ML dependencies."""
        try:
            data = json.loads(content)
            for dep_type in ("dependencies", "devDependencies"):
                deps = data.get(dep_type, {})
                for name, version in deps.items():
                    matched = AI_FRAMEWORKS.get(name.lower())
                    if matched:
                        entry = {"name": matched["name"], "version": version, "type": matched["type"]}
                        category = matched["category"]
                        if category == "llm":
                            result["llm_providers"].append(entry)
                        elif category == "vector_db":
                            result["vector_dbs"].append(entry)
                        elif category == "ml_framework":
                            result["ml_frameworks"].append(entry)
                        else:
                            result["frameworks"].append(entry)
        except json.JSONDecodeError:
            pass

    def _scan_pip_deps(self, content: str, result: dict[str, list[dict[str, Any]]]) -> None:
        """Scan requirements.txt or pyproject.toml for AI/ML dependencies."""
        for line in content.split("\n"):
            line = line.strip()
            if not line or line.startswith("#") or line.startswith("-") or line.startswith("["):
                continue
            pkg = re.split(r"[=<>!~@]", line)[0].strip().lower()
            if not pkg:
                continue

            matched = AI_FRAMEWORKS.get(pkg)
            if not matched:
                continue

            # Try to extract version
            version_match = re.search(r"[=<>!~]+([\w.]+)", line)
            version = version_match.group(1) if version_match else ""

            entry = {"name": matched["name"], "version": version, "type": matched["type"]}
            category = matched["category"]
            if category == "llm":
                if entry not in result["llm_providers"]:
                    result["llm_providers"].append(entry)
            elif category == "vector_db":
                if entry not in result["vector_dbs"]:
                    result["vector_dbs"].append(entry)
            elif category == "ml_framework":
                if entry not in result["ml_frameworks"]:
                    result["ml_frameworks"].append(entry)
            else:
                if entry not in result["frameworks"]:
                    result["frameworks"].append(entry)

    async def _scan_source_patterns(
        self, owner: str, name: str, branch: str, blobs: list[dict]
    ) -> dict[str, Any]:
        """Scan source code for AI/ML code patterns."""
        source_extensions = {".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".rs", ".java"}
        source_files = [b for b in blobs if self._get_ext(b.get("path", "")) in source_extensions]
        source_files = source_files[:20]  # limit

        matches: dict[str, list[dict]] = {
            "rag_patterns": [],
            "prompt_patterns": [],
            "agent_patterns": [],
            "ml_patterns": [],
        }
        total = 0

        if not self._contents:
            return {"categories": matches, "total_matches": 0}

        for file_info in source_files:
            path = file_info.get("path", "")
            content = await self._contents.read_file(owner, name, path, branch)
            if not content:
                continue

            for category, patterns in AI_CODE_PATTERNS.items():
                for pattern_def in patterns:
                    pattern = pattern_def["pattern"]
                    if pattern.search(content):
                        matches[category].append({
                            "file": path,
                            "pattern_name": pattern_def["name"],
                        })
                        total += 1

        return {
            "categories": {k: v[:10] for k, v in matches.items()},
            "total_matches": total,
        }

    def _detect_model_files(self, blobs: list[dict]) -> dict[str, Any]:
        """Detect model files and model-serving infrastructure."""
        model_files = []
        for blob in blobs:
            path = blob.get("path", "")
            ext = self._get_ext(path)
            if ext in MODEL_FILE_EXTS:
                model_files.append({
                    "path": path,
                    "size_bytes": blob.get("size", 0),
                })

        return {
            "count": len(model_files),
            "files": model_files[:10],  # cap
            "total_size_bytes": sum(f.get("size", 0) for f in model_files),
        }

    def _detect_ai_config(self, paths: set[str]) -> dict[str, Any]:
        """Detect AI-specific configuration files."""
        ai_config_files = []
        indicators = []

        for p in paths:
            lower = p.lower()
            if any(kw in lower for kw in ["openai", "anthropic", "llm", "model", "ai_", "embedding"]):
                if not lower.endswith((".py", ".js", ".ts", ".jsx", ".tsx")):
                    ai_config_files.append(p)
            if "dockerfile" in lower and "gpu" in lower or "cuda" in lower:
                indicators.append("GPU/CUDA Support")
            if lower.endswith("environment.yml") or lower.endswith("environment.yaml"):
                indicators.append("Conda Environment")

        return {
            "has_ai_config": len(ai_config_files) > 0 or len(indicators) > 0,
            "config_files": ai_config_files[:5],
            "indicators": indicators,
        }

    def _summarize_frameworks(self, deps: dict[str, list[dict]]) -> list[dict[str, Any]]:
        """Summarize all detected AI frameworks into a flat list."""
        frameworks = []
        for category, items in deps.items():
            for item in items:
                frameworks.append({
                    "name": item["name"],
                    "category": category,
                    "version": item.get("version", ""),
                })
        return frameworks

    def _compute_capabilities(self, frameworks: list[dict], patterns: dict) -> list[str]:
        """Compute high-level AI capability labels."""
        capabilities = []
        names = {f["name"].lower() for f in frameworks}
        pattern_cats = {k for k, v in patterns.get("categories", {}).items() if v}

        if "langchain" in names or "llamaindex" in names or "langchain core" in names:
            capabilities.append("RAG Framework")
        if "openai" in names or "anthropic" in names or any("llm" in str(f) for f in frameworks):
            capabilities.append("LLM Integration")
        if "chromadb" in names or "pinecone" in names or "faiss" in names or "pgvector" in names:
            capabilities.append("Vector Database")
        if "crewai" in names or "autogen" in names or "langgraph" in names:
            capabilities.append("Agent Framework")
        if "rag_patterns" in pattern_cats:
            capabilities.append("RAG Implementation")
        if "agent_patterns" in pattern_cats:
            capabilities.append("Agent Implementation")
        if "pytorch" in names or "tensorflow" in names:
            capabilities.append("Deep Learning")
        if "ml_patterns" in pattern_cats:
            capabilities.append("Machine Learning")
        if "prompt_patterns" in pattern_cats:
            capabilities.append("Prompt Engineering")
        if "sentence-transformers" in names or "transformers" in names:
            capabilities.append("NLP/Embeddings")

        return capabilities

    def _compute_ai_score(
        self,
        frameworks_count: int,
        pattern_count: int,
        has_model_files: bool,
        has_config: bool,
    ) -> int:
        """Compute AI readiness score 0-100."""
        score = 0
        score += min(frameworks_count * 15, 40)
        score += min(pattern_count * 8, 30)
        if has_model_files:
            score += 15
        if has_config:
            score += 15
        return min(100, score)

    @staticmethod
    def _get_ext(path: str) -> str:
        name = path.split("/")[-1]
        if "." not in name:
            return ""
        if name.startswith(".") and name.count(".") == 1:
            return ""
        _, ext = name.rsplit(".", 1)
        return f".{ext.lower()}"
