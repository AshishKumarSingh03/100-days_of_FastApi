"""
Day 001 Solution - Complete FastAPI Setup & First API

This is a production-ready Book Library API demonstrating:
- Proper project structure
- Pydantic v2 models for validation
- Path and query parameters
- GET and POST operations
- Error handling with HTTPException
- Type hints throughout
- Async/await pattern
"""

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Annotated


# ============== Models ==============

class BookCreate(BaseModel):
    """Schema for creating a new book"""
    title: str = Field(..., min_length=1, max_length=200)
    author: str = Field(..., min_length=1, max_length=100)
    year: int = Field(..., ge=1000, le=datetime.now().year)
    genre: str | None = Field(None, max_length=50)


class BookResponse(BaseModel):
    """Schema for book response"""
    id: int
    title: str
    author: str
    year: int
    genre: str | None
    created_at: datetime


class BookListResponse(BaseModel):
    """Schema for paginated book list"""
    items: list[BookResponse]
    total: int
    skip: int
    limit: int


# ============== Application Setup ==============

app = FastAPI(
    title="Book Library API",
    description="A simple book library management API",
    version="0.1.0"
)

# Mock in-memory database
books_db: list[dict] = []
next_book_id: int = 1


# ============== Endpoints ==============

@app.get("/")
async def root():
    """Root endpoint - API information"""
    return {
        "message": "Welcome to Book Library API",
        "version": "0.1.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring"""
    return {
        "status": "healthy",
        "service": "book-library-api",
        "timestamp": datetime.now()
    }


@app.get("/books/", response_model=BookListResponse)
async def list_books(
    skip: Annotated[int, Query(ge=0, description="Number of books to skip")] = 0,
    limit: Annotated[int, Query(ge=1, le=100, description="Max books to return")] = 10,
    genre: Annotated[str | None, Query(description="Filter by genre")] = None,
    min_year: Annotated[int | None, Query(ge=1000, description="Minimum publication year")] = None
):
    """
    List all books with optional filtering and pagination
    
    Query Parameters:
    - skip: Number of books to skip (default: 0)
    - limit: Max books to return (default: 10, max: 100)
    - genre: Filter by genre (optional)
    - min_year: Filter books published after this year (optional)
    """
    # Start with all books
    filtered_books = books_db.copy()
    
    # Apply genre filter
    if genre:
        filtered_books = [
            book for book in filtered_books 
            if book.get("genre") and book["genre"].lower() == genre.lower()
        ]
    
    # Apply year filter
    if min_year:
        filtered_books = [
            book for book in filtered_books 
            if book["year"] >= min_year
        ]
    
    # Get total before pagination
    total = len(filtered_books)
    
    # Apply pagination
    paginated_books = filtered_books[skip:skip + limit]
    
    return BookListResponse(
        items=paginated_books,
        total=total,
        skip=skip,
        limit=limit
    )


@app.get("/books/{book_id}", response_model=BookResponse)
async def get_book(book_id: int):
    """
    Get a specific book by ID
    
    Path Parameters:
    - book_id: The unique identifier of the book
    
    Returns:
    - BookResponse: The requested book
    
    Raises:
    - 404: If book not found
    """
    # Find book in database
    for book in books_db:
        if book["id"] == book_id:
            return book
    
    # Book not found
    raise HTTPException(
        status_code=404,
        detail=f"Book with id {book_id} not found"
    )


@app.post("/books/", response_model=BookResponse, status_code=201)
async def create_book(book: BookCreate):
    """
    Create a new book
    
    Request Body:
    - title: Book title (1-200 characters)
    - author: Author name (1-100 characters)
    - year: Publication year (1000-current year)
    - genre: Optional genre (max 50 characters)
    
    Returns:
    - BookResponse: The created book with assigned ID
    
    Validation:
    - Automatically returns 422 for invalid data
    """
    global next_book_id
    
    # Create book object
    book_data = book.model_dump()
    book_data["id"] = next_book_id
    book_data["created_at"] = datetime.now()
    
    # Add to database
    books_db.append(book_data)
    
    # Increment ID for next book
    next_book_id += 1
    
    return book_data


# ============== Advanced Challenge Solution ==============

@app.get("/books/advanced/search")
async def search_books(
    keyword: Annotated[str | None, Query(description="Search in title and author")] = None,
    min_rating: Annotated[float | None, Query(ge=0.0, le=5.0)] = None
):
    """
    Advanced search endpoint (Challenge Extension)
    
    This demonstrates additional query parameter patterns
    """
    results = books_db.copy()
    
    if keyword:
        keyword_lower = keyword.lower()
        results = [
            book for book in results
            if keyword_lower in book["title"].lower() or 
               keyword_lower in book["author"].lower()
        ]
    
    if min_rating:
        # Would filter by rating if we had that field
        pass
    
    return {"results": results, "count": len(results)}


# ============== Main Entry Point ==============

if __name__ == "__main__":
    import uvicorn
    
    # Seed some sample data for testing
    sample_books = [
        {
            "id": 1,
            "title": "The Great Gatsby",
            "author": "F. Scott Fitzgerald",
            "year": 1925,
            "genre": "Fiction",
            "created_at": datetime.now()
        },
        {
            "id": 2,
            "title": "To Kill a Mockingbird",
            "author": "Harper Lee",
            "year": 1960,
            "genre": "Fiction",
            "created_at": datetime.now()
        },
        {
            "id": 3,
            "title": "1984",
            "author": "George Orwell",
            "year": 1949,
            "genre": "Dystopian",
            "created_at": datetime.now()
        }
    ]
    books_db.extend(sample_books)
    next_book_id = 4
    
    print("📚 Starting Book Library API...")
    print("📖 Docs available at: http://localhost:8000/docs")
    print("🔍 ReDoc available at: http://localhost:8000/redoc")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
