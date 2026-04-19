"""
Day 064 Solution: Advanced API Search & Filtering
Demonstrates sophisticated search and filtering patterns.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="Advanced API Search & Filtering",
    description="Sophisticated search and filtering patterns demonstration",
    version="1.0.0"
)

# Enums
class SearchType(str, Enum):
    FULL_TEXT = "full_text"
    FUZZY = "fuzzy"
    REGEX = "regex"
    WILDCARD = "wildcard"
    PHRASE = "phrase"

class FilterOperator(str, Enum):
    EQUALS = "equals"
    NOT_EQUALS = "not_equals"
    GREATER_THAN = "greater_than"
    LESS_THAN = "less_than"
    CONTAINS = "contains"
    IN = "in"
    NOT_IN = "not_in"

class SortOrder(str, Enum):
    ASC = "asc"
    DESC = "desc"

# Models
class SearchQuery(BaseModel):
    query: str
    search_type: SearchType = SearchType.FULL_TEXT
    fields: List[str] = []
    filters: Dict[str, Any] = {}
    sort_by: Optional[str] = None
    sort_order: SortOrder = SortOrder.ASC
    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)
    highlight: bool = False
    facets: List[str] = []

class FilterCondition(BaseModel):
    field: str
    operator: FilterOperator
    value: Any
    case_sensitive: bool = False

class SearchResult(BaseModel):
    id: str
    title: str
    content: str
    score: float
    highlights: Dict[str, List[str]] = {}
    metadata: Dict[str, Any] = {}

class FacetResult(BaseModel):
    field: str
    values: List[Dict[str, Any]]
    total: int

class SearchResponse(BaseModel):
    query: str
    total: int
    results: List[SearchResult]
    facets: Dict[str, FacetResult] = {}
    took_ms: float
    suggestions: List[str] = []

# Advanced Search Engine
class AdvancedSearchEngine:
    def __init__(self):
        self.documents = {}
        self.index = {}
        self.facets = {}
        self.next_doc_id = 1
    
    def add_document(self, title: str, content: str, metadata: Dict[str, Any] = None) -> str:
        """Add document to search index"""
        doc_id = f"doc_{self.next_doc_id:06d}"
        self.next_doc_id += 1
        
        document = {
            "id": doc_id,
            "title": title,
            "content": content,
            "metadata": metadata or {},
            "created_at": datetime.now()
        }
        
        self.documents[doc_id] = document
        self._index_document(doc_id, document)
        
        return doc_id
    
    def _index_document(self, doc_id: str, document: Dict[str, Any]):
        """Index document for search"""
        # Create inverted index
        text = f"{document['title']} {document['content']}".lower()
        words = text.split()
        
        for word in words:
            if word not in self.index:
                self.index[word] = []
            if doc_id not in self.index[word]:
                self.index[word].append(doc_id)
        
        # Index metadata fields for faceting
        metadata = document.get("metadata", {})
        for field, value in metadata.items():
            if field not in self.facets:
                self.facets[field] = {}
            
            if isinstance(value, list):
                for v in value:
                    if v not in self.facets[field]:
                        self.facets[field][v] = []
                    if doc_id not in self.facets[field][v]:
                        self.facets[field][v].append(doc_id)
            else:
                if value not in self.facets[field]:
                    self.facets[field][value] = []
                if doc_id not in self.facets[field][value]:
                    self.facets[field][value].append(doc_id)
    
    async def search(self, search_query: SearchQuery) -> SearchResponse:
        """Perform advanced search"""
        start_time = datetime.now()
        
        # Get initial candidate documents
        candidate_docs = set()
        
        if search_query.query:
            if search_query.search_type == SearchType.FULL_TEXT:
                candidate_docs = self._full_text_search(search_query.query)
            elif search_query.search_type == SearchType.FUZZY:
                candidate_docs = self._fuzzy_search(search_query.query)
            elif search_query.search_type == SearchType.REGEX:
                candidate_docs = self._regex_search(search_query.query)
            elif search_query.search_type == SearchType.WILDCARD:
                candidate_docs = self._wildcard_search(search_query.query)
            elif search_query.search_type == SearchType.PHRASE:
                candidate_docs = self._phrase_search(search_query.query)
        else:
            candidate_docs = set(self.documents.keys())
        
        # Apply filters
        filtered_docs = self._apply_filters(candidate_docs, search_query.filters)
        
        # Get document details and calculate scores
        results = []
        for doc_id in filtered_docs:
            document = self.documents[doc_id]
            score = self._calculate_score(document, search_query)
            
            highlights = {}
            if search_query.highlight:
                highlights = self._generate_highlights(document, search_query.query)
            
            result = SearchResult(
                id=doc_id,
                title=document["title"],
                content=document["content"][:200] + "..." if len(document["content"]) > 200 else document["content"],
                score=score,
                highlights=highlights,
                metadata=document["metadata"]
            )
            results.append(result)
        
        # Sort results
        if search_query.sort_by:
            results = self._sort_results(results, search_query.sort_by, search_query.sort_order)
        else:
            results.sort(key=lambda x: x.score, reverse=True)
        
        # Apply pagination
        total = len(results)
        paginated_results = results[search_query.offset:search_query.offset + search_query.limit]
        
        # Generate facets
        facets = {}
        if search_query.facets:
            facets = self._generate_facets(search_query.facets, filtered_docs)
        
        # Generate suggestions
        suggestions = self._generate_suggestions(search_query.query)
        
        end_time = datetime.now()
        took_ms = (end_time - start_time).total_seconds() * 1000
        
        return SearchResponse(
            query=search_query.query,
            total=total,
            results=paginated_results,
            facets=facets,
            took_ms=took_ms,
            suggestions=suggestions
        )
    
    def _full_text_search(self, query: str) -> set:
        """Perform full text search"""
        query_words = query.lower().split()
        matching_docs = set()
        
        for word in query_words:
            if word in self.index:
                matching_docs.update(self.index[word])
        
        return matching_docs
    
    def _fuzzy_search(self, query: str) -> set:
        """Perform fuzzy search"""
        query_words = query.lower().split()
        matching_docs = set()
        
        for word in query_words:
            # Find similar words (simplified Levenshtein distance)
            for indexed_word in self.index.keys():
                if self._levenshtein_distance(word, indexed_word) <= 2:
                    matching_docs.update(self.index[indexed_word])
        
        return matching_docs
    
    def _regex_search(self, query: str) -> set:
        """Perform regex search"""
        import re
        try:
            pattern = re.compile(query, re.IGNORECASE)
            matching_docs = set()
            
            for doc_id, document in self.documents.items():
                text = f"{document['title']} {document['content']}"
                if pattern.search(text):
                    matching_docs.add(doc_id)
            
            return matching_docs
        except re.error:
            return set()
    
    def _wildcard_search(self, query: str) -> set:
        """Perform wildcard search"""
        import fnmatch
        
        matching_docs = set()
        query_lower = query.lower()
        
        for word in self.index.keys():
            if fnmatch.fnmatch(word, query_lower):
                matching_docs.update(self.index[word])
        
        return matching_docs
    
    def _phrase_search(self, query: str) -> set:
        """Perform phrase search"""
        query_lower = query.lower()
        matching_docs = set()
        
        for doc_id, document in self.documents.items():
            text = f"{document['title']} {document['content']}".lower()
            if query_lower in text:
                matching_docs.add(doc_id)
        
        return matching_docs
    
    def _apply_filters(self, doc_ids: set, filters: Dict[str, Any]) -> set:
        """Apply filters to search results"""
        if not filters:
            return doc_ids
        
        filtered_docs = set(doc_ids)
        
        for field, condition in filters.items():
            docs_to_remove = set()
            
            for doc_id in filtered_docs:
                document = self.documents[doc_id]
                value = self._get_field_value(document, field)
                
                if not self._matches_condition(value, condition):
                    docs_to_remove.add(doc_id)
            
            filtered_docs -= docs_to_remove
        
        return filtered_docs
    
    def _get_field_value(self, document: Dict[str, Any], field: str) -> Any:
        """Get field value from document"""
        if field in document:
            return document[field]
        elif field in document.get("metadata", {}):
            return document["metadata"][field]
        return None
    
    def _matches_condition(self, value: Any, condition: Any) -> bool:
        """Check if value matches condition"""
        if isinstance(condition, dict):
            operator = condition.get("operator", "equals")
            expected = condition.get("value")
            
            if operator == "equals":
                return value == expected
            elif operator == "not_equals":
                return value != expected
            elif operator == "greater_than":
                return value > expected
            elif operator == "less_than":
                return value < expected
            elif operator == "contains":
                return expected in str(value)
            elif operator == "in":
                return value in expected
            elif operator == "not_in":
                return value not in expected
        else:
            return value == condition
        
        return False
    
    def _calculate_score(self, document: Dict[str, Any], search_query: SearchQuery) -> float:
        """Calculate relevance score"""
        score = 0.0
        
        if search_query.query:
            query_words = search_query.query.lower().split()
            text = f"{document['title']} {document['content']}".lower()
            
            # Title matches get higher score
            title_words = document["title"].lower().split()
            title_matches = sum(1 for word in query_words if word in title_words)
            score += title_matches * 10
            
            # Content matches
            content_matches = sum(1 for word in query_words if word in text)
            score += content_matches * 5
            
            # Exact phrase match gets bonus
            if search_query.search_type == SearchType.PHRASE:
                if search_query.query.lower() in text:
                    score += 20
        
        # Add recency bonus
        created_at = document.get("created_at")
        if created_at:
            days_old = (datetime.now() - created_at).days
            if days_old < 7:
                score += 5
            elif days_old < 30:
                score += 2
        
        return score
    
    def _generate_highlights(self, document: Dict[str, Any], query: str) -> Dict[str, List[str]]:
        """Generate search highlights"""
        highlights = {}
        query_words = query.lower().split()
        
        # Highlight title
        title = document["title"]
        title_highlights = []
        for word in query_words:
            if word.lower() in title.lower():
                start = title.lower().find(word.lower())
                if start != -1:
                    end = start + len(word)
                    highlighted = title[:start] + f"<mark>{title[start:end]}</mark>" + title[end:]
                    title_highlights.append(highlighted)
        
        if title_highlights:
            highlights["title"] = title_highlights
        
        # Highlight content
        content = document["content"]
        content_highlights = []
        for word in query_words:
            if word.lower() in content.lower():
                # Find first occurrence
                start = content.lower().find(word.lower())
                if start != -1:
                    # Get context around match
                    context_start = max(0, start - 50)
                    context_end = min(len(content), start + len(word) + 50)
                    context = content[context_start:context_end]
                    
                    # Highlight the word
                    highlighted_word = f"<mark>{word}</mark>"
                    highlighted_context = context.replace(word, highlighted_word)
                    content_highlights.append(highlighted_context)
        
        if content_highlights:
            highlights["content"] = content_highlights
        
        return highlights
    
    def _sort_results(self, results: List[SearchResult], sort_by: str, sort_order: SortOrder) -> List[SearchResult]:
        """Sort search results"""
        reverse = sort_order == SortOrder.DESC
        
        if sort_by == "score":
            return sorted(results, key=lambda x: x.score, reverse=reverse)
        elif sort_by == "title":
            return sorted(results, key=lambda x: x.title.lower(), reverse=reverse)
        elif sort_by == "created_at":
            return sorted(results, key=lambda x: x.metadata.get("created_at", ""), reverse=reverse)
        
        return results
    
    def _generate_facets(self, facet_fields: List[str], doc_ids: set) -> Dict[str, FacetResult]:
        """Generate facet results"""
        facets = {}
        
        for field in facet_fields:
            if field in self.facets:
                facet_values = {}
                
                for value, docs in self.facets[field].items():
                    count = len(docs & doc_ids)
                    if count > 0:
                        facet_values[value] = count
                
                if facet_values:
                    facets[field] = FacetResult(
                        field=field,
                        values=[{"value": k, "count": v} for k, v in facet_values.items()],
                        total=len(facet_values)
                    )
        
        return facets
    
    def _generate_suggestions(self, query: str) -> List[str]:
        """Generate search suggestions"""
        suggestions = []
        query_lower = query.lower()
        
        # Find similar words in index
        for word in self.index.keys():
            if word.startswith(query_lower) and word != query_lower:
                suggestions.append(word)
        
        return sorted(suggestions)[:5]
    
    def _levenshtein_distance(self, s1: str, s2: str) -> int:
        """Calculate Levenshtein distance between two strings"""
        if len(s1) < len(s2):
            return self._levenshtein_distance(s2, s1)
        
        if len(s2) == 0:
            return len(s1)
        
        previous_row = list(range(len(s2) + 1))
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row
        
        return previous_row[-1]
    
    def get_search_statistics(self) -> Dict[str, Any]:
        """Get search engine statistics"""
        return {
            "total_documents": len(self.documents),
            "indexed_words": len(self.index),
            "faceted_fields": list(self.facets.keys()),
            "average_document_length": sum(
                len(doc["title"]) + len(doc["content"]) 
                for doc in self.documents.values()
            ) / len(self.documents) if self.documents else 0
        }

# Initialize search engine
search_engine = AdvancedSearchEngine()

# Add sample documents
sample_docs = [
    {
        "title": "FastAPI Tutorial",
        "content": "Learn how to build fast APIs with FastAPI framework. This tutorial covers basic concepts, routing, dependencies, and advanced features.",
        "metadata": {"category": "tutorial", "difficulty": "beginner", "tags": ["fastapi", "python", "web"]},
        "created_at": datetime.now()
    },
    {
        "title": "Advanced Python Patterns",
        "content": "Explore advanced Python programming patterns including decorators, generators, context managers, and metaclasses.",
        "metadata": {"category": "article", "difficulty": "advanced", "tags": ["python", "patterns", "advanced"]},
        "created_at": datetime.now()
    },
    {
        "title": "Database Design Principles",
        "content": "Understanding database design principles including normalization, indexing, and query optimization strategies.",
        "metadata": {"category": "article", "difficulty": "intermediate", "tags": ["database", "design", "sql"]},
        "created_at": datetime.now()
    },
    {
        "title": "REST API Best Practices",
        "content": "Best practices for designing and implementing RESTful APIs including versioning, error handling, and security.",
        "metadata": {"category": "guide", "difficulty": "intermediate", "tags": ["rest", "api", "best-practices"]},
        "created_at": datetime.now()
    },
    {
        "title": "Microservices Architecture",
        "content": "Introduction to microservices architecture, service communication, patterns, and deployment strategies.",
        "metadata": {"category": "article", "difficulty": "advanced", "tags": ["microservices", "architecture", "distributed"]},
        "created_at": datetime.now()
    }
]

for doc in sample_docs:
    search_engine.add_document(
        doc["title"],
        doc["content"],
        doc["metadata"]
    )

# API Endpoints
@app.post("/search")
async def search(search_query: SearchQuery):
    """Perform advanced search"""
    result = await search_engine.search(search_query)
    return result.dict()

@app.post("/documents")
async def add_document(title: str, content: str, metadata: Dict[str, Any] = None):
    """Add document to search index"""
    doc_id = search_engine.add_document(title, content, metadata)
    return {"document_id": doc_id, "message": "Document added successfully"}

@app.get("/documents/{doc_id}")
async def get_document(doc_id: str):
    """Get document by ID"""
    document = search_engine.documents.get(doc_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return document

@app.get("/search/statistics")
async def get_search_statistics():
    """Get search engine statistics"""
    return search_engine.get_search_statistics()

# Demo endpoints
@app.post("/demo/search-comparison")
async def search_comparison_demo():
    """Compare different search types"""
    
    query = "python programming"
    
    search_types = [
        SearchType.FULL_TEXT,
        SearchType.FUZZY,
        SearchType.PHRASE,
        SearchType.REGEX
    ]
    
    comparison_results = []
    
    for search_type in search_types:
        search_query = SearchQuery(
            query=query,
            search_type=search_type,
            limit=10
        )
        
        result = await search_engine.search(search_query)
        
        comparison_results.append({
            "search_type": search_type.value,
            "total_results": result.total,
            "top_results": [r.title for r in result.results[:3]],
            "took_ms": result.took_ms
        })
    
    return {
        "message": "Search comparison demo completed",
        "query": query,
        "results": comparison_results
    }

@app.post("/demo/advanced-filtering")
async def advanced_filtering_demo():
    """Demonstrate advanced filtering capabilities"""
    
    search_query = SearchQuery(
        query="",
        filters={
            "category": {"operator": "equals", "value": "article"},
            "difficulty": {"operator": "in", "value": ["intermediate", "advanced"]},
            "tags": {"operator": "contains", "value": "python"}
        },
        sort_by="title",
        sort_order=SortOrder.ASC,
        facets=["category", "difficulty", "tags"]
    )
    
    result = await search_engine.search(search_query)
    
    return {
        "message": "Advanced filtering demo completed",
        "filters_applied": search_query.filters,
        "search_result": result.dict()
    }

@app.post("/demo/faceted-search")
async def faceted_search_demo():
    """Demonstrate faceted search"""
    
    search_query = SearchQuery(
        query="api",
        facets=["category", "difficulty", "tags"],
        limit=5
    )
    
    result = await search_engine.search(search_query)
    
    return {
        "message": "Faceted search demo completed",
        "query": search_query.query,
        "facets": {k: v.dict() for k, v in result.facets.items()},
        "results": [r.dict() for r in result.results],
        "total": result.total
    }

@app.post("/demo/search-with-highlights")
async def search_with_highlights_demo():
    """Demonstrate search with highlighting"""
    
    search_query = SearchQuery(
        query="FastAPI",
        search_type=SearchType.FULL_TEXT,
        highlight=True,
        limit=3
    )
    
    result = await search_engine.search(search_query)
    
    return {
        "message": "Search with highlights demo completed",
        "query": search_query.query,
        "results": [
            {
                "id": r.id,
                "title": r.title,
                "highlights": r.highlights,
                "score": r.score
            }
            for r in result.results
        ]
    }

@app.post("/demo/fuzzy-search-demo")
async def fuzzy_search_demo():
    """Demonstrate fuzzy search capabilities"""
    
    # Test with misspelled queries
    test_queries = [
        "fastapi",  # Correct
        "fastapy",  # Misspelled
        "faztapi",  # More misspelled
        "pythun",   # Python misspelled
        "databaze"   # Database misspelled
    ]
    
    results = []
    
    for query in test_queries:
        search_query = SearchQuery(
            query=query,
            search_type=SearchType.FUZZY,
            limit=5
        )
        
        result = await search_engine.search(search_query)
        
        results.append({
            "query": query,
            "total_results": result.total,
            "suggestions": result.suggestions,
            "top_results": [r.title for r in result.results[:3]]
        })
    
    return {
        "message": "Fuzzy search demo completed",
        "results": results
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Search & Filtering",
        "search_types": [t.value for t in SearchType],
        "filter_operators": [o.value for o in FilterOperator],
        "sort_orders": [o.value for o in SortOrder],
        "endpoints": {
            "search": "POST /search",
            "documents": {
                "add": "POST /documents",
                "get": "GET /documents/{doc_id}"
            },
            "statistics": "GET /search/statistics"
        },
        "demo": {
            "search_comparison": "/demo/search-comparison",
            "advanced_filtering": "/demo/advanced-filtering",
            "faceted_search": "/demo/faceted-search",
            "search_highlights": "/demo/search-with-highlights",
            "fuzzy_search": "/demo/fuzzy-search-demo"
        },
        "features": [
            "Multiple search types (full-text, fuzzy, regex, wildcard, phrase)",
            "Advanced filtering with operators",
            "Faceted search",
            "Search highlighting",
            "Sorting and pagination",
            "Search suggestions",
            "Relevance scoring",
            "Performance metrics"
        ],
        "search_concepts": {
            "full_text_search": "Search across all document content",
            "fuzzy_search": "Find similar terms with typos",
            "regex_search": "Pattern-based matching",
            "wildcard_search": "Use wildcards in queries",
            "phrase_search": "Match exact phrases",
            "faceted_search": "Group results by categories",
            "highlighting": "Highlight matching terms"
        },
        "filtering_capabilities": {
            "field_filters": "Filter by specific fields",
            "range_filters": "Filter by value ranges",
            "list_filters": "Filter by multiple values",
            "text_filters": "Filter by text content",
            "date_filters": "Filter by date ranges"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
