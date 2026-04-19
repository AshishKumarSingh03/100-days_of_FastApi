# Day 073 - Vector Databases Deep Dive

🎯 **Objective**
Master vector databases for semantic search and AI-powered applications.

📚 **Concepts Covered**
- Vector database types (Chroma, Pinecone, Weaviate, Qdrant)
- Embedding models
- Similarity metrics (cosine, Euclidean, dot product)
- Indexing strategies
- Hybrid search (vector + metadata)
- Performance optimization

## Implementation

**Pinecone Integration:**
```python
import pinecone
from typing import List, Dict

class PineconeService:
    def __init__(self, api_key: str, environment: str):
        pinecone.init(api_key=api_key, environment=environment)
        self.index = None
    
    async def create_index(
        self,
        name: str,
        dimension: int = 1536,
        metric: str = "cosine"
    ):
        if name not in pinecone.list_indexes():
            pinecone.create_index(
                name=name,
                dimension=dimension,
                metric=metric
            )
        self.index = pinecone.Index(name)
    
    async def upsert_vectors(
        self,
        vectors: List[tuple],  # [(id, vector, metadata)]
        namespace: str = ""
    ):
        """Insert or update vectors"""
        await self.index.upsert(
            vectors=vectors,
            namespace=namespace
        )
    
    async def query_similar(
        self,
        query_vector: List[float],
        top_k: int = 10,
        filter_dict: Dict = None,
        include_metadata: bool = True
    ):
        """Query similar vectors"""
        response = await self.index.query(
            vector=query_vector,
            top_k=top_k,
            filter=filter_dict,
            include_metadata=include_metadata
        )
        return response.matches
    
    async def delete_vectors(self, ids: List[str]):
        """Delete vectors by ID"""
        await self.index.delete(ids=ids)
```

**Hybrid Search:**
```python
class HybridSearchService:
    def __init__(self, vector_db, keyword_index):
        self.vector_db = vector_db
        self.keyword_index = keyword_index  # Elasticsearch/Whoosh
    
    async def search(
        self,
        query: str,
        alpha: float = 0.7  # Weight for vector search
    ):
        # Vector search
        query_embedding = generate_embedding(query)
        vector_results = await self.vector_db.query_similar(
            query_embedding,
            top_k=20
        )
        
        # Keyword search
        keyword_results = self.keyword_index.search(query, limit=20)
        
        # Combine results with weighted scoring
        combined_scores = {}
        
        for i, result in enumerate(vector_results):
            doc_id = result.id
            score = (1 - i / len(vector_results)) * alpha
            combined_scores[doc_id] = score
        
        for i, result in enumerate(keyword_results):
            doc_id = result.id
            score = (1 - i / len(keyword_results)) * (1 - alpha)
            combined_scores[doc_id] = combined_scores.get(doc_id, 0) + score
        
        # Sort by combined score
        ranked = sorted(
            combined_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return ranked[:10]
```

🔍 **Real-World Context**
Semantic search engines, recommendation systems, duplicate detection, content clustering, similarity matching
