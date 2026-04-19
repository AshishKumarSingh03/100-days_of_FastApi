# Day 001 - FastAPI Setup & First API

🎯 **Objective**
By the end of this day, you will have a fully functional FastAPI development environment and understand how to create your first production-ready API endpoint with proper error handling and type safety.

📚 **Concepts Covered**
- FastAPI framework installation and setup
- Uvicorn ASGI server configuration
- Path operations (GET, POST)
- Path parameters with type validation
- Query parameters with defaults
- Request/Response models with Pydantic
- Automatic OpenAPI documentation
- Async/await basics in FastAPI

🧠 **Theory**

## Why FastAPI?

FastAPI is a modern, high-performance web framework for building APIs with Python 3.7+ based on standard Python type hints. It exists to solve critical problems in API development:

**The Problem:**
Traditional Python web frameworks (Flask, Django) require extensive boilerplate for:
- Input validation
- Type conversion
- Documentation generation
- Async support (often an afterthought)

**The FastAPI Solution:**
- **Type Hints Everywhere**: Leverages Python's type system for automatic validation and serialization
- **Async-Native**: Built on Starlette and Pydantic, designed for async from the ground up
- **Zero-Shot Documentation**: Automatically generates interactive OpenAPI docs (Swagger UI, ReDoc)
- **Performance**: On par with Node.js and Go thanks to async support

**Trade-offs:**
- ✅ Pros: High performance, less boilerplate, excellent developer experience, built-in validation
- ⚠️ Cons: Requires Python 3.7+, learning curve for async concepts, smaller ecosystem than Django/Flask
- 🎯 Sweet Spot: High-performance APIs, microservices, real-time applications, ML model serving

## Understanding Path Operations

In RESTful APIs, **path operations** (HTTP methods) define what action to perform on a resource:

- `GET` → Retrieve data (safe, idempotent)
- `POST` → Create new resource
- `PUT` → Replace entire resource
- `PATCH` → Partial update
- `DELETE` → Remove resource

FastAPI maps these directly to Python functions using decorators, making the code intuitive and maintainable.

## Path vs Query Parameters

**Path Parameters** (`/users/{user_id}`):
- Part of the URL path
- Required by default
- Used to identify specific resources
- Example: `/users/123` → `user_id = 123`

**Query Parameters** (`/users?skip=0&limit=10`):
- Appended after `?` in the URL
- Optional (can have defaults)
- Used for filtering, pagination, sorting
- Example: `/users?active=true&limit=50`

Understanding when to use each is crucial for RESTful API design.

🔍 **Real-World Context**

This setup is used in production systems for:
- **Microservices Architecture**: Each service exposes well-defined API endpoints
- **ML Model Serving**: Deploy machine learning models as REST APIs
- **Backend-for-Frontend (BFF)**: Custom APIs for mobile/web clients
- **Internal Tools**: Admin panels, dashboards, monitoring systems

Companies like Netflix, Uber, and Microsoft use FastAPI for its performance and developer productivity. The automatic validation and documentation reduce bugs and onboarding time for new developers.
