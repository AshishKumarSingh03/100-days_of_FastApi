# 🤝 Contributing to 100 Days of FastAPI

Thank you for your interest in contributing to this comprehensive FastAPI learning resource! This guide will help you get started.

## 🎯 How to Contribute

### 🐛 Reporting Issues
Found a bug or have a suggestion? Please:

1. **Check existing issues** first to avoid duplicates
2. **Use clear, descriptive titles**
3. **Provide detailed information**:
   - Day number (e.g., Day 045)
   - Expected vs actual behavior
   - Error messages (if any)
   - Environment details (Python version, OS, etc.)
4. **Include code examples** when possible
5. **Use appropriate labels** (bug, enhancement, documentation)

### 💡 Feature Requests
Want to add new content or improve existing material?

1. **Propose changes** with clear rationale
2. **Consider the learning progression** - how does this fit?
3. **Provide examples** of what you'd like to see
4. **Think about prerequisites** - what should learners know first?

### 📝 Documentation Improvements
Help us make the content clearer and more accessible:

1. **Fix typos and grammar errors**
2. **Improve explanations** in README.md or tasks.md
3. **Add more examples** to clarify complex concepts
4. **Update outdated information** (dependencies, API changes)
5. **Translate content** to other languages

### 💻 Code Contributions
Want to contribute code examples or solutions?

#### Adding New Days
1. **Follow the existing structure**:
   ```
   day-XXX/
   ├── README.md           # Day overview and concepts
   ├── tasks.md           # Hands-on exercises
   ├── requirements.txt    # Dependencies
   ├── examples/          # Example code snippets
   │   ├── example1.py
   │   └── example2.py
   └── solution/          # Complete working solution
       └── main.py       # FastAPI application
   ```

2. **Include comprehensive content**:
   - Clear explanations in README.md
   - Progressive difficulty in tasks.md
   - Working code examples
   - Complete, tested solution
   - Proper requirements.txt

3. **Quality standards**:
   - Code should be PEP 8 compliant
   - Include type hints
   - Add docstrings to functions
   - Test your code before submitting
   - Follow FastAPI best practices

#### Improving Existing Days
1. **Fix bugs** in existing solutions
2. **Add alternative approaches** to problems
3. **Improve performance** of existing code
4. **Add more examples** for complex concepts
5. **Update dependencies** to latest versions

## 🚀 Development Setup

### Fork and Clone
```bash
# Fork the repository
git clone https://github.com/AshishKumarSingh03/100-days_of_FastApi.git
cd 100-days_of_FastApi

# Add upstream remote
git remote add upstream https://github.com/AshishKumarSingh03/100-days_of_FastApi.git
```

### Create Development Environment
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -r requirements.txt
pip install black flake8 mypy pytest pre-commit
```

### Set Up Pre-commit Hooks
```bash
pre-commit install
```

## 📋 Contribution Workflow

### 1. Create an Issue
- Discuss your idea in an issue first
- Get feedback from maintainers
- Plan your approach

### 2. Create a Branch
```bash
# Create descriptive branch name
git checkout -b feature/day-XXX-improvement
# or
git checkout -b fix/day-XXX-bug-fix
```

### 3. Make Your Changes
- Follow the existing code style
- Add tests for new functionality
- Update documentation
- Keep changes focused and atomic

### 4. Test Your Changes
```bash
# Run tests
pytest

# Check code style
black .
flake8 .

# Type checking
mypy .
```

### 5. Commit Your Changes
```bash
# Stage changes
git add .

# Commit with clear message
git commit -m "feat: Add comprehensive examples for Day 045

- Add 3 new examples demonstrating middleware patterns
- Update tasks.md with additional exercises
- Improve documentation clarity"
```

### 6. Push and Create Pull Request
```bash
# Push to your fork
git push origin feature/day-XXX-improvement

# Create pull request on GitHub
# Use clear title and description
# Reference any related issues
```

## 📋 Pull Request Guidelines

### PR Title Format
Use conventional commits format:
- `feat:` for new features
- `fix:` for bug fixes
- `docs:` for documentation changes
- `style:` for code style changes
- `refactor:` for code refactoring
- `test:` for adding tests
- `chore:` for maintenance tasks

### PR Description
Include:
1. **Clear description** of changes
2. **Why** these changes are needed
3. **How** you tested the changes
4. **Screenshots** if applicable
5. **Related issues** using `#` notation

### Review Process
1. **Automated checks** must pass
2. **Code review** by maintainers
3. **Testing** on different environments
4. **Documentation review** for clarity

## 🎯 Areas Needing Contributions

### 🌱 Translation
- Translate README.md to other languages
- Create localized versions of tasks.md
- Add language-specific examples

### 💻 Code Examples
- Add alternative implementations
- Include more real-world scenarios
- Add integration examples with popular services

### 📚 Documentation
- Improve explanations for complex topics
- Add more diagrams and visuals
- Create video tutorials
- Write blog posts about specific days

### 🧪 Testing
- Add unit tests for solutions
- Create integration test suites
- Add performance benchmarks
- Test on different Python versions

### 🚀 Advanced Topics
- Cloud deployment guides
- Docker optimization
- Kubernetes configurations
- CI/CD pipeline examples
- Performance optimization guides

## 📋 Style Guidelines

### Code Style
```python
# Use type hints
def create_user(user_data: dict) -> User:
    """Create a new user."""
    return User(**user_data)

# Follow PEP 8
# Use descriptive variable names
# Add docstrings
# Keep functions focused
```

### Documentation Style
```markdown
# Use clear headings
# Include code examples
# Add explanations
# Use consistent formatting
# Include prerequisites
```

### Commit Message Style
```
type(scope): brief description

More detailed explanatory text (if needed). Wrap at 72 characters.

Closes #123
```

## 🏆 Recognition

### Contributor Types
- 🌟 **Regular Contributors**: 5+ contributions
- 🚀 **Active Contributors**: 10+ contributions
- 💎 **Core Contributors**: 20+ contributions
- 👑 **Maintainers**: Ongoing project maintenance

### Benefits
- Recognition in README.md
- Contributor badge for GitHub profile
- Invitation to maintainer discussions
- Opportunity to shape FastAPI education

## 📞 Get Help

### Questions?
- **Create an issue** with "question" label
- **Join Discord community** (link in README.md)
- **Start a discussion** on GitHub
- **Email maintainers** (if private)

### Stuck on a Contribution?
1. **Ask for help** early in the PR
2. **Mark as draft** if work in progress
3. **Request review** when ready
4. **Be open to feedback**

## 📋 Project Values

### Educational Focus
- **Clarity over cleverness**
- **Progressive difficulty**
- **Real-world applications**
- **Hands-on learning**

### Quality Standards
- **Working code** is required
- **Clear explanations** are essential
- **Comprehensive coverage** of topics
- **Modern best practices**

### Community Guidelines
- **Be welcoming and inclusive**
- **Provide constructive feedback**
- **Help others learn**
- **Share knowledge freely**

## 🎉 Thank You!

Every contribution helps make FastAPI education more accessible and effective. Whether you're fixing a typo, adding a new example, or suggesting a major improvement, your effort is valued and appreciated.

**Together, we're building the most comprehensive FastAPI learning resource!** 🚀

---

## 👨‍💻 Author

**Created by Ashish** - FastAPI enthusiast and educator

- **LinkedIn**: https://www.linkedin.com/in/ashish-iith/
- **GitHub**: https://github.com/AshishKumarSingh03

### Get in Touch
- 🎓 **Learning Support**: FastAPI questions and guidance
- 💬 **Collaboration**: Open to projects and partnerships
- 📚 **Course Improvements**: Help make this resource better
- 🚀 **Opportunities**: Speaking, consulting, teaching

---

*Last Updated: Always Current*
*Contributors: Welcome Always*
*License: MIT (See LICENSE.md)*
