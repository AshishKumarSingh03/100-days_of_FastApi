# Day 063 - Tasks

## Task 1: Singleton Implementation

Create singleton class:
1. Metaclass approach
2. Verify only one instance
3. Thread-safe implementation
4. Test concurrent access

---

## Task 2: Configuration Singleton

App configuration manager:
1. Singleton config class
2. Load from environment
3. Access from anywhere
4. Hot reload support

---

## Task 3: Basic Builder

Simple builder pattern:
1. Product class
2. Builder with fluent interface
3. Step-by-step construction
4. Build method returns product

---

## Task 4: SQL Query Builder

Real-world builder:
1. SELECT, FROM, WHERE clauses
2. JOIN support
3. GROUP BY, HAVING
4. ORDER BY, LIMIT

---

## Task 5: Director Class

Use director with builder:
1. Director knows recipe
2. Uses builder steps
3. Returns constructed object
4. Different recipes

---

## 🧪 Assignment

Build **Report Generation System**:

**Requirements:**
- Singleton services:
  - ReportRegistry (tracks all reports)
  - TemplateCache (caches templates)
  - EmailService (single connection pool)
- Builder pattern for reports:
  ```python
  report = (ReportBuilder()
      .with_title("Monthly Sales")
      .add_section("summary", summary_data)
      .add_section("details", detail_data)
      .add_chart("trend", chart_data)
      .with_format("PDF")
      .with_recipients(["boss@company.com"])
      .build())
  ```
- Director for common reports:
  - MonthlyReportDirector
  - WeeklyReportDirector
  - CustomReportDirector
- Multiple output formats:
  - PDF builder
  - HTML builder
  - Excel builder
  - CSV builder
- Chaining and composition

**Example builder:**
```python
class ReportBuilder:
    def __init__(self):
        self.reset()
    
    def reset(self):
        self._report = Report()
    
    def with_title(self, title: str):
        self._report.title = title
        return self
    
    def add_section(self, name: str, data: dict):
        self._report.sections.append({
            "name": name,
            "data": data
        })
        return self
    
    def build(self) -> Report:
        report = self._report
        self.reset()
        return report
```

---

## 🚀 Advanced Challenge

1. **Abstract Factory + Builder**: Family of builders
2. **Prototype Pattern**: Clone existing reports
3. **Object Pool**: Reuse expensive objects
4. **Multiton**: Multiple keyed singletons

**Next Day:** Multi-Tenant Architecture
