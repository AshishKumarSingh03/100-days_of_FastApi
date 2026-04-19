"""
Day 004 Solution - Movie Streaming API

Features:
- Response models with field exclusion
- Computed fields (profit, duration_formatted)
- Nested serialization (movies with actors)
- Different responses for list vs detail
"""

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, computed_field
from datetime import datetime
from typing import Annotated


# ============== Models ==============

class ActorBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    role: str = Field(..., max_length=200)


class ActorCreate(ActorBase):
    pass


class ActorResponse(ActorBase):
    id: int
    movie_id: int


class MovieCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=300)
    director: str = Field(..., max_length=150)
    duration_minutes: int = Field(..., gt=0)
    release_year: int = Field(..., ge=1900, le=datetime.now().year + 5)
    budget: float = Field(..., gt=0)  # Internal - excluded from response
    revenue: float = Field(..., gt=0)
    rating: float | None = Field(None, ge=0, le=10)


class MovieSummary(BaseModel):
    """For list view - minimal info"""
    id: int
    title: str
    director: str
    release_year: int


class MovieDetail(BaseModel):
    """For detail view - full info"""
    id: int
    title: str
    director: str
    duration_formatted: str
    release_year: int
    profit: float
    rating: float | None
    rating_category: str | None = None
    revenue: float | None = None  # Only shown for admin
    cast: list[ActorResponse] = Field(default_factory=list)
    
    @computed_field
    def duration_formatted(self) -> str:
        hours = self.duration_minutes // 60
        minutes = self.duration_minutes % 60
        return f"{hours}h {minutes}m"
    
    @computed_field
    def profit(self) -> float:
        return self.revenue - self.budget
    
    @computed_field
    def rating_category(self) -> str | None:
        if self.rating is None:
            return None
        if self.rating < 5:
            return "Poor"
        elif self.rating < 7:
            return "Average"
        elif self.rating < 9:
            return "Good"
        else:
            return "Excellent"


# ============== Application Setup ==============

app = FastAPI(
    title="Movie Streaming API",
    description="Response model serialization example",
    version="0.1.0"
)

# Mock databases
movies_db: list[dict] = []
actors_db: list[dict] = []
next_movie_id: int = 1
next_actor_id: int = 1


# ============== Endpoints ==============

@app.post("/movies/", status_code=201)
async def create_movie(movie: MovieCreate):
    """Create a new movie"""
    global next_movie_id
    
    movie_data = movie.model_dump()
    movie_data["id"] = next_movie_id
    movies_db.append(movie_data)
    next_movie_id += 1
    
    return movie_data


@app.get("/movies/", response_model=list[MovieSummary])
async def list_movies():
    """List all movies (summary view)"""
    return movies_db


@app.get("/movies/{movie_id}")
async def get_movie(
    movie_id: int,
    admin: Annotated[bool, Query()] = False
):
    """
    Get movie details
    
    Query Parameters:
    - admin: If true, shows revenue field (default: false)
    """
    # Find movie
    movie = None
    for m in movies_db:
        if m["id"] == movie_id:
            movie = m
            break
    
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    
    # Get actors for this movie
    movie_actors = [a for a in actors_db if a["movie_id"] == movie_id]
    
    # Build response
    response_data = movie.copy()
    response_data["cast"] = movie_actors
    
    # Hide revenue if not admin
    if not admin:
        response_data["revenue"] = None
    
    return response_data


@app.post("/movies/{movie_id}/actors/", status_code=201)
async def add_actor_to_movie(movie_id: int, actor: ActorCreate):
    """Add an actor to a movie"""
    global next_actor_id
    
    # Verify movie exists
    movie_exists = any(m["id"] == movie_id for m in movies_db)
    if not movie_exists:
        raise HTTPException(status_code=404, detail="Movie not found")
    
    actor_data = actor.model_dump()
    actor_data["id"] = next_actor_id
    actor_data["movie_id"] = movie_id
    actors_db.append(actor_data)
    next_actor_id += 1
    
    return actor_data


@app.get("/movies/{movie_id}/cast", response_model=list[ActorResponse])
async def get_movie_cast(movie_id: int):
    """Get all actors in a movie"""
    return [a for a in actors_db if a["movie_id"] == movie_id]


# ============== Sample Data ==============

def seed_sample_data():
    """Seed sample movies and actors"""
    global movies_db, next_movie_id, actors_db, next_actor_id
    
    # Sample movies
    sample_movies = [
        {
            "id": 1,
            "title": "The Matrix",
            "director": "Wachowski Sisters",
            "duration_minutes": 136,
            "release_year": 1999,
            "budget": 63000000,
            "revenue": 467200000,
            "rating": 8.7
        },
        {
            "id": 2,
            "title": "Inception",
            "director": "Christopher Nolan",
            "duration_minutes": 148,
            "release_year": 2010,
            "budget": 160000000,
            "revenue": 836800000,
            "rating": 8.8
        },
        {
            "id": 3,
            "title": "The Room",
            "director": "Tommy Wiseau",
            "duration_minutes": 99,
            "release_year": 2003,
            "budget": 6000000,
            "revenue": 1900000,
            "rating": 3.7
        }
    ]
    
    movies_db.extend(sample_movies)
    next_movie_id = 4
    
    # Sample actors
    sample_actors = [
        {"id": 1, "name": "Keanu Reeves", "role": "Neo", "movie_id": 1},
        {"id": 2, "name": "Laurence Fishburne", "role": "Morpheus", "movie_id": 1},
        {"id": 3, "name": "Leonardo DiCaprio", "role": "Cobb", "movie_id": 2},
        {"id": 4, "name": "Tommy Wiseau", "role": "Johnny", "movie_id": 3}
    ]
    
    actors_db.extend(sample_actors)
    next_actor_id = 5


if __name__ == "__main__":
    import uvicorn
    
    seed_sample_data()
    
    print("🎬 Starting Movie Streaming API...")
    print("📖 Docs: http://localhost:8000/docs")
    print("\nEndpoints:")
    print("- GET /movies/ - List all movies (summary)")
    print("- GET /movies/{id} - Get movie details")
    print("- GET /movies/{id}?admin=true - Show revenue")
    print("- POST /movies/{id}/actors/ - Add actor")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
