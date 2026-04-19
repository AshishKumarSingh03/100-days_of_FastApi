# Day 072 - Prompt Engineering & RAG Basics

🎯 **Objective**
Master prompt engineering techniques and Retrieval-Augmented Generation (RAG) for accurate, context-aware AI responses.

📚 **Concepts Covered**
- Advanced prompt patterns
- Few-shot learning
- Chain-of-thought reasoning
- Vector embeddings
- Semantic search
- Document retrieval
- Context window management

## Implementation

**Vector Store Setup:**
```python
from langchain.vectorstores import Chroma
from langchain.embeddings import OpenAIEmbeddings
from langchain.document_loaders import TextLoader
from langchain.text_splitter import CharacterTextSplitter

class RAGService:
    def __init__(self, documents_path: str):
        self.embeddings = OpenAIEmbeddings()
        
        # Load and split documents
        loader = TextLoader(documents_path)
        documents = loader.load()
        text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=0)
        texts = text_splitter.split_documents(documents)
        
        # Create vector store
        self.vectorstore = Chroma.from_documents(
            texts,
            self.embeddings,
            persist_directory="./chroma_db"
        )
    
    async def retrieve_context(self, query: str, k: int = 3) -> list[str]:
        """Retrieve relevant documents for query"""
        docs = self.vectorstore.similarity_search(query, k=k)
        return [doc.page_content for doc in docs]
    
    async def generate_with_context(
        self,
        query: str,
        llm_service: LLMService
    ) -> str:
        """Generate answer using retrieved context"""
        context = await self.retrieve_context(query)
        
        prompt = f"""Use the following context to answer the question.

Context:
{' '.join(context)}

Question: {query}

Answer:"""
        
        return await llm_service.generate_text(prompt)
```

**Advanced Prompt Patterns:**
```python
class PromptTemplates:
    FEW_SHOT = """You are a product description writer.

Example 1:
Input: Wireless headphones with noise cancellation
Output: Experience crystal-clear audio with our premium wireless headphones featuring active noise cancellation technology.

Example 2:
Input: Ergonomic office chair
Output: Transform your workspace with this ergonomically-designed office chair, providing optimal comfort and support throughout your workday.

Now write a product description for:
Input: {product}
Output:"""

    CHAIN_OF_THOUGHT = """Let's solve this step by step.

Problem: {problem}

Step 1: Understand what's being asked
Step 2: Identify relevant information
Step 3: Work through the solution logically
Step 4: Verify the answer

Solution:"""

    CONTEXT_AUGMENTED = """You are a helpful assistant with access to a knowledge base.

Relevant Context:
{context}

Instructions:
- Use the provided context to answer accurately
- If the context doesn't contain the answer, say so
- Cite specific parts of the context when possible

Question: {question}

Answer:"""
```

🔍 **Real-World Context**
Intelligent chatbots, documentation search, research assistants, legal document analysis, medical diagnosis support
