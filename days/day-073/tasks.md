# Day 073 - Tasks

## Task 1: Chroma DB Setup

Local vector database:
1. Install chromadb
2. Create collection
3. Add documents with embeddings
4. Query by similarity

---

## Task 2: Pinecone Cloud

Managed vector service:
1. Create Pinecone account
2. Initialize index
3. Upsert vectors
4. Query with filters

---

## Task 3: Similarity Metrics

Compare distance measures:
1. Cosine similarity
2. Euclidean distance
3. Dot product
4. Test which works best

---

## Task 4: Metadata Filtering

Filter vector results:
1. Store metadata with vectors
2. Filter by date range
3. Filter by category
4. Combine multiple filters

---

## Task 5: Hybrid Search

Vector + keyword search:
1. Implement both searches
2. Weighted combination
3. Compare with each alone
4. Tune alpha parameter

---

## 🧪 Assignment

Build **Semantic Code Search Engine**:

**Requirements:**
- Code indexing:
  - Parse code files (Python, JS, etc.)
  - Extract functions/classes
  - Generate code embeddings
  - Store with metadata (file, line, language)
- Search interface:
  - Natural language queries
  - Find similar code patterns
  - Filter by language/file type
  - Rank by relevance
- Advanced features:
  - Example-based search (find code like this)
  - Function signature search
  - API usage patterns
  - Duplicate detection
- Integration:
  - GitHub repository sync
  - Local file system indexing
  - Real-time updates on file change
  - IDE plugin API

**Example search:**
```python
@app.get("/search/code")
async def search_code(
    q: str,
    language: str = None,
    max_results: int = 10,
    search_service: HybridSearchService = Depends()
):
    # Generate query embedding
    query_embedding = generate_embedding(q)
    
    # Build filter
    filters = {}
    if language:
        filters["language"] = language
    
    # Search
    results = await search_service.search(
        query=q,
        query_vector=query_embedding,
        top_k=max_results,
        filter_dict=filters
    )
    
    return {
        "results": [
            {
                "file": r.metadata["file"],
                "line": r.metadata["line"],
                "code": r.metadata["code_snippet"],
                "similarity": r.score,
                "language": r.metadata["language"]
            }
            for r in results
        ]
    }
```

---

## 🚀 Advanced Challenge

1. **Multi-Modal Search**: Search code with images/diagrams
2. **Cross-Language**: Find equivalent code in different languages
3. **Temporal Search**: Track code evolution over time
4. **Collaborative Filtering**: Recommend based on similar developers

**Next Day:** Building AI-Powered APIs
