"""
Example 3: Database Relationship Patterns
Demonstrates different relationship patterns in SQLAlchemy.
"""

from fastapi import FastAPI, HTTPException, Depends, status
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Table, Text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.sql import select, update, delete

app = FastAPI(title="Database Relationship Patterns")

# Database Setup
DATABASE_URL = "sqlite+aiosqlite:///./relationships.db"
Base = declarative_base()

engine = create_async_engine(DATABASE_URL, echo=True)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_db() -> AsyncSession:
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()

# Association table for many-to-many relationships
student_course = Table(
    'student_course',
    Base.metadata,
    Column('student_id', Integer, ForeignKey('students.id'), primary_key=True),
    Column('course_id', Integer, ForeignKey('courses.id'), primary_key=True),
    Column('enrolled_at', DateTime, default=datetime.utcnow),
    Column('grade', String(2))
)

# Models demonstrating different relationship patterns

# One-to-One: User and Profile
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # One-to-One relationship
    profile = relationship("Profile", back_populates="user", uselist=False, cascade="all, delete-orphan")

class Profile(Base):
    __tablename__ = "profiles"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    bio = Column(Text)
    avatar_url = Column(String)
    date_of_birth = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Back reference
    user = relationship("User", back_populates="profile")

# One-to-Many: Author and Books
class Author(Base):
    __tablename__ = "authors"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True)
    birth_date = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # One-to-Many relationship
    books = relationship("Book", back_populates="author", cascade="all, delete-orphan")

class Book(Base):
    __tablename__ = "books"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    isbn = Column(String, unique=True, index=True)
    publication_date = Column(DateTime)
    price = Column(Float, nullable=False)
    author_id = Column(Integer, ForeignKey("authors.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Back reference
    author = relationship("Author", back_populates="books")

# Many-to-Many: Students and Courses
class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True)
    enrollment_date = Column(DateTime, default=datetime.utcnow)
    
    # Many-to-Many relationship
    courses = relationship("Course", secondary=student_course, back_populates="students")

class Course(Base):
    __tablename__ = "courses"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    code = Column(String, unique=True, index=True)
    credits = Column(Integer, nullable=False)
    description = Column(Text)
    
    # Many-to-Many relationship
    students = relationship("Student", secondary=student_course, back_populates="courses")

# Self-Referencing: Employee and Manager
class Employee(Base):
    __tablename__ = "employees"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True)
    position = Column(String, nullable=False)
    salary = Column(Float, nullable=False)
    hire_date = Column(DateTime, default=datetime.utcnow)
    
    # Self-referencing relationship
    manager_id = Column(Integer, ForeignKey("employees.id"))
    manager = relationship("Employee", remote_side=[id], backref="subordinates")

# Schemas
class UserCreate(BaseModel):
    email: str
    username: str

class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class ProfileCreate(BaseModel):
    first_name: str
    last_name: str
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    date_of_birth: Optional[datetime] = None

class ProfileResponse(BaseModel):
    id: int
    user_id: int
    first_name: str
    last_name: str
    bio: Optional[str]
    avatar_url: Optional[str]
    date_of_birth: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True

class UserWithProfile(UserResponse):
    profile: Optional[ProfileResponse] = None
    
    class Config:
        from_attributes = True

class AuthorCreate(BaseModel):
    name: str
    email: str
    birth_date: Optional[datetime] = None

class AuthorResponse(BaseModel):
    id: int
    name: str
    email: str
    birth_date: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True

class BookCreate(BaseModel):
    title: str
    isbn: str
    publication_date: Optional[datetime] = None
    price: float = Field(..., gt=0)

class BookResponse(BaseModel):
    id: int
    title: str
    isbn: str
    publication_date: Optional[datetime]
    price: float
    author_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class AuthorWithBooks(AuthorResponse):
    books: List[BookResponse] = []
    
    class Config:
        from_attributes = True

class StudentCreate(BaseModel):
    name: str
    email: str

class StudentResponse(BaseModel):
    id: int
    name: str
    email: str
    enrollment_date: datetime
    
    class Config:
        from_attributes = True

class CourseCreate(BaseModel):
    name: str
    code: str
    credits: int = Field(..., gt=0)
    description: Optional[str] = None

class CourseResponse(BaseModel):
    id: int
    name: str
    code: str
    credits: int
    description: Optional[str]
    
    class Config:
        from_attributes = True

class StudentWithCourses(StudentResponse):
    courses: List[CourseResponse] = []
    
    class Config:
        from_attributes = True

class EmployeeCreate(BaseModel):
    name: str
    email: str
    position: str
    salary: float = Field(..., gt=0)
    manager_id: Optional[int] = None

class EmployeeResponse(BaseModel):
    id: int
    name: str
    email: str
    position: str
    salary: float
    hire_date: datetime
    manager_id: Optional[int]
    
    class Config:
        from_attributes = True

class EmployeeHierarchy(EmployeeResponse):
    manager: Optional[EmployeeResponse] = None
    subordinates: List[EmployeeResponse] = []
    
    class Config:
        from_attributes = True

# Service Classes
class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_user_with_profile(self, user_data: UserCreate, profile_data: ProfileCreate) -> User:
        """Create user with profile in one transaction"""
        # Check if email/username exists
        existing_user = await self.db.execute(
            select(User).where((User.email == user_data.email) | (User.username == user_data.username))
        )
        if existing_user.scalar_one_or_none():
            raise ValueError("Email or username already exists")
        
        # Create user
        user = User(email=user_data.email, username=user_data.username)
        self.db.add(user)
        await self.db.flush()  # Get user ID
        
        # Create profile
        profile = Profile(
            user_id=user.id,
            first_name=profile_data.first_name,
            last_name=profile_data.last_name,
            bio=profile_data.bio,
            avatar_url=profile_data.avatar_url,
            date_of_birth=profile_data.date_of_birth
        )
        self.db.add(profile)
        
        await self.db.commit()
        await self.db.refresh(user)
        await self.db.refresh(user, attribute_names=['profile'])
        
        return user
    
    async def get_user_with_profile(self, user_id: int) -> Optional[User]:
        """Get user with their profile"""
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        
        if user:
            await self.db.refresh(user, attribute_names=['profile'])
        
        return user

class AuthorService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_author_with_books(self, author_data: AuthorCreate, books_data: List[BookCreate]) -> Author:
        """Create author with multiple books"""
        # Check if email exists
        existing_author = await self.db.execute(
            select(Author).where(Author.email == author_data.email)
        )
        if existing_author.scalar_one_or_none():
            raise ValueError("Author email already exists")
        
        # Create author
        author = Author(
            name=author_data.name,
            email=author_data.email,
            birth_date=author_data.birth_date
        )
        self.db.add(author)
        await self.db.flush()
        
        # Create books
        for book_data in books_data:
            # Check if ISBN exists
            existing_book = await self.db.execute(
                select(Book).where(Book.isbn == book_data.isbn)
            )
            if existing_book.scalar_one_or_none():
                raise ValueError(f"Book ISBN {book_data.isbn} already exists")
            
            book = Book(
                title=book_data.title,
                isbn=book_data.isbn,
                publication_date=book_data.publication_date,
                price=book_data.price,
                author_id=author.id
            )
            self.db.add(book)
        
        await self.db.commit()
        await self.db.refresh(author, attribute_names=['books'])
        
        return author
    
    async def get_author_with_books(self, author_id: int) -> Optional[Author]:
        """Get author with all their books"""
        result = await self.db.execute(select(Author).where(Author.id == author_id))
        author = result.scalar_one_or_none()
        
        if author:
            await self.db.refresh(author, attribute_names=['books'])
        
        return author

class CourseService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def enroll_student_in_course(self, student_id: int, course_id: int, grade: Optional[str] = None) -> bool:
        """Enroll student in course (many-to-many relationship)"""
        # Check if student and course exist
        student_result = await self.db.execute(select(Student).where(Student.id == student_id))
        student = student_result.scalar_one_or_none()
        
        course_result = await self.db.execute(select(Course).where(Course.id == course_id))
        course = course_result.scalar_one_or_none()
        
        if not student or not course:
            raise ValueError("Student or course not found")
        
        # Check if already enrolled
        existing_enrollment = await self.db.execute(
            select(student_course).where(
                (student_course.c.student_id == student_id) & 
                (student_course.c.course_id == course_id)
            )
        )
        
        if existing_enrollment.scalar_one_or_none():
            raise ValueError("Student already enrolled in this course")
        
        # Create enrollment
        enrollment = student_course.insert().values(
            student_id=student_id,
            course_id=course_id,
            grade=grade
        )
        
        await self.db.execute(enrollment)
        await self.db.commit()
        
        return True
    
    async def get_student_with_courses(self, student_id: int) -> Optional[Student]:
        """Get student with all their courses"""
        result = await self.db.execute(select(Student).where(Student.id == student_id))
        student = result.scalar_one_or_none()
        
        if student:
            await self.db.refresh(student, attribute_names=['courses'])
        
        return student
    
    async def get_course_with_students(self, course_id: int) -> Optional[Course]:
        """Get course with all enrolled students"""
        result = await self.db.execute(select(Course).where(Course.id == course_id))
        course = result.scalar_one_or_none()
        
        if course:
            await self.db.refresh(course, attribute_names=['students'])
        
        return course

class EmployeeService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_employee_with_manager(self, employee_data: EmployeeCreate) -> Employee:
        """Create employee with manager relationship"""
        # Check if email exists
        existing_employee = await self.db.execute(
            select(Employee).where(Employee.email == employee_data.email)
        )
        if existing_employee.scalar_one_or_none():
            raise ValueError("Employee email already exists")
        
        # Validate manager exists if specified
        if employee_data.manager_id:
            manager_result = await self.db.execute(
                select(Employee).where(Employee.id == employee_data.manager_id)
            )
            if not manager_result.scalar_one_or_none():
                raise ValueError("Manager not found")
        
        # Create employee
        employee = Employee(
            name=employee_data.name,
            email=employee_data.email,
            position=employee_data.position,
            salary=employee_data.salary,
            manager_id=employee_data.manager_id
        )
        
        self.db.add(employee)
        await self.db.commit()
        await self.db.refresh(employee)
        
        return employee
    
    async def get_employee_hierarchy(self, employee_id: int) -> Optional[Employee]:
        """Get employee with manager and subordinates"""
        result = await self.db.execute(select(Employee).where(Employee.id == employee_id))
        employee = result.scalar_one_or_none()
        
        if employee:
            # Load manager and subordinates
            await self.db.refresh(employee, attribute_names=['manager', 'subordinates'])
        
        return employee

# Dependency injection
def get_user_service(db: AsyncSession = Depends(get_db)) -> UserService:
    return UserService(db)

def get_author_service(db: AsyncSession = Depends(get_db)) -> AuthorService:
    return AuthorService(db)

def get_course_service(db: AsyncSession = Depends(get_db)) -> CourseService:
    return CourseService(db)

def get_employee_service(db: AsyncSession = Depends(get_db)) -> EmployeeService:
    return EmployeeService(db)

# API Endpoints

# One-to-One endpoints
@app.post("/users/with-profile", response_model=UserWithProfile, status_code=status.HTTP_201_CREATED)
async def create_user_with_profile(
    user_data: UserCreate,
    profile_data: ProfileCreate,
    user_service: UserService = Depends(get_user_service)
):
    """Create user with profile (one-to-one relationship)"""
    try:
        user = await user_service.create_user_with_profile(user_data, profile_data)
        return user
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@app.get("/users/{user_id}/with-profile", response_model=UserWithProfile)
async def get_user_with_profile(
    user_id: int,
    user_service: UserService = Depends(get_user_service)
):
    """Get user with profile"""
    user = await user_service.get_user_with_profile(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

# One-to-Many endpoints
@app.post("/authors/with-books", response_model=AuthorWithBooks, status_code=status.HTTP_201_CREATED)
async def create_author_with_books(
    author_data: AuthorCreate,
    books_data: List[BookCreate],
    author_service: AuthorService = Depends(get_author_service)
):
    """Create author with books (one-to-many relationship)"""
    try:
        author = await author_service.create_author_with_books(author_data, books_data)
        return author
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@app.get("/authors/{author_id}/with-books", response_model=AuthorWithBooks)
async def get_author_with_books(
    author_id: int,
    author_service: AuthorService = Depends(get_author_service)
):
    """Get author with all books"""
    author = await author_service.get_author_with_books(author_id)
    if not author:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Author not found")
    return author

# Many-to-Many endpoints
@app.post("/students/{student_id}/enroll/{course_id}")
async def enroll_student(
    student_id: int,
    course_id: int,
    grade: Optional[str] = None,
    course_service: CourseService = Depends(get_course_service)
):
    """Enroll student in course (many-to-many relationship)"""
    try:
        success = await course_service.enroll_student_in_course(student_id, course_id, grade)
        return {"message": "Student enrolled successfully", "success": success}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@app.get("/students/{student_id}/with-courses", response_model=StudentWithCourses)
async def get_student_with_courses(
    student_id: int,
    course_service: CourseService = Depends(get_course_service)
):
    """Get student with all courses"""
    student = await course_service.get_student_with_courses(student_id)
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    return student

@app.get("/courses/{course_id}/with-students", response_model=CourseResponse)
async def get_course_with_students(
    course_id: int,
    course_service: CourseService = Depends(get_course_service)
):
    """Get course with all students"""
    course = await course_service.get_course_with_students(course_id)
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")
    return course

# Self-referencing endpoints
@app.post("/employees/", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
async def create_employee(
    employee_data: EmployeeCreate,
    employee_service: EmployeeService = Depends(get_employee_service)
):
    """Create employee with manager (self-referencing relationship)"""
    try:
        employee = await employee_service.create_employee_with_manager(employee_data)
        return employee
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@app.get("/employees/{employee_id}/hierarchy", response_model=EmployeeHierarchy)
async def get_employee_hierarchy(
    employee_id: int,
    employee_service: EmployeeService = Depends(get_employee_service)
):
    """Get employee with manager and subordinates"""
    employee = await employee_service.get_employee_hierarchy(employee_id)
    if not employee:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")
    return employee

# Database initialization
@app.on_event("startup")
async def startup_event():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

# Demo endpoint
@app.post("/demo/create-sample-data")
async def create_sample_data(
    user_service: UserService = Depends(get_user_service),
    author_service: AuthorService = Depends(get_author_service),
    course_service: CourseService = Depends(get_course_service),
    employee_service: EmployeeService = Depends(get_employee_service)
):
    """Create sample data demonstrating all relationship patterns"""
    
    results = {}
    
    # One-to-One: User with Profile
    try:
        user = await user_service.create_user_with_profile(
            UserCreate(email="alice@example.com", username="alice"),
            ProfileCreate(first_name="Alice", last_name="Johnson", bio="Software Developer")
        )
        results["one_to_one"] = "Created user with profile"
    except ValueError:
        results["one_to_one"] = "User with profile already exists"
    
    # One-to-Many: Author with Books
    try:
        author = await author_service.create_author_with_books(
            AuthorCreate(name="J.K. Rowling", email="jk@example.com"),
            [
                BookCreate(title="Harry Potter 1", isbn="1234567890", price=19.99),
                BookCreate(title="Harry Potter 2", isbn="1234567891", price=21.99)
            ]
        )
        results["one_to_many"] = "Created author with books"
    except ValueError:
        results["one_to_many"] = "Author with books already exists"
    
    # Many-to-Many: Students and Courses
    # (This would require creating students and courses first, then enrolling)
    results["many_to_many"] = "Many-to-many relationships require separate endpoints"
    
    # Self-referencing: Employee hierarchy
    try:
        # Create manager first
        manager = await employee_service.create_employee_with_manager(
            EmployeeCreate(
                name="John Doe",
                email="john@example.com",
                position="CEO",
                salary=100000.0
            )
        )
        
        # Create employee with manager
        employee = await employee_service.create_employee_with_manager(
            EmployeeCreate(
                name="Jane Smith",
                email="jane@example.com",
                position="CTO",
                salary=80000.0,
                manager_id=manager.id
            )
        )
        results["self_referencing"] = "Created employee hierarchy"
    except ValueError:
        results["self_referencing"] = "Employee hierarchy already exists"
    
    return {
        "message": "Sample data creation completed",
        "results": results,
        "relationship_patterns": [
            "One-to-One: User <-> Profile",
            "One-to-Many: Author -> Books",
            "Many-to-Many: Students <-> Courses",
            "Self-referencing: Employee -> Manager"
        ]
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Database Relationship Patterns",
        "patterns": {
            "one_to_one": "User has one Profile",
            "one_to_many": "Author has many Books",
            "many_to_many": "Students enroll in many Courses",
            "self_referencing": "Employee has Manager"
        },
        "endpoints": {
            "user_profile": "/users/with-profile",
            "author_books": "/authors/with-books",
            "student_courses": "/students/{id}/with-courses",
            "employee_hierarchy": "/employees/{id}/hierarchy"
        },
        "features": [
            "Cascade operations",
            "Eager loading",
            "Relationship validation",
            "Transactional consistency"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
