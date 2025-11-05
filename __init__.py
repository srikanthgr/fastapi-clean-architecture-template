"""
Clean Architecture implementation for FastAPI.

This package implements Clean Architecture principles with the following layers:
- Domain: Core business logic, entities, value objects, repository interfaces
- Application: Use cases, service interfaces, application services
- Infrastructure: External services, repository implementations, persistence
- Presentation: Controllers, routers, guards, middleware
- Cross-cutting: Mappers, pipes, exception filters, logging
"""
