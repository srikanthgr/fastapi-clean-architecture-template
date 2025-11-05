# FastAPI Clean Architecture Template

A production-ready FastAPI template implementing Clean Architecture principles. This template provides a solid foundation for building scalable, maintainable, and testable FastAPI applications.

## 🏗️ Architecture Overview

This template follows **Clean Architecture** principles, organizing code into distinct layers with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                       │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────┐  │
│  │   Controllers   │  │     Guards      │  │ Middleware  │  │
│  │   (FastAPI)     │  │  (Auth, etc.)   │  │ (CORS, Log) │  │
│  └─────────────────┘  └─────────────────┘  └─────────────┘  │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                   APPLICATION LAYER                        │
│  ┌─────────────────┐  ┌─────────────────┐                  │
│  │   Use Cases     │  │ Service Interfaces│                │
│  │ (Business Logic)│  │   (Contracts)    │                  │
│  └─────────────────┘  └─────────────────┘                  │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                     DOMAIN LAYER                           │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────┐  │
│  │    Entities     │  │  Value Objects  │  │ Repositories│  │
│  │ (User, Message) │  │ (Credentials)   │  │ (Interfaces)│  │
│  └─────────────────┘  └─────────────────┘  └─────────────┘  │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                  INFRASTRUCTURE LAYER                      │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────┐  │
│  │   External      │  │   Persistence   │  │   External  │  │
│  │   Services      │  │  (Repositories) │  │    APIs     │  │
│  │ (Auth, AI)      │  │  (Database)     │  │ (OpenAI)    │  │
│  └─────────────────┘  └─────────────────┘  └─────────────┘  │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                 CROSS-CUTTING CONCERNS                     │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────┐  │
│  │     Mappers     │  │      Pipes      │  │ Exception   │  │
│  │ (DTO Mapping)   │  │ (Validation)    │  │  Handlers   │  │
│  └─────────────────┘  └─────────────────┘  └─────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## 📁 Project Structure

```
fastapi-clean-architecture-template/
├── application/              # Application Layer
│   ├── interfaces/           # Service interfaces (contracts)
│   │   ├── ai_service.py
│   │   └── auth_service.py
│   └── use_cases/            # Business use cases
│       ├── user_use_cases.py
│       └── conversation_use_cases.py
│
├── domain/                   # Domain Layer (Core Business Logic)
│   ├── entities/             # Business entities
│   │   └── user.py
│   ├── repositories/         # Repository interfaces
│   │   ├── user_repository.py
│   │   └── conversation_repository.py
│   └── value_objects/        # Value objects
│       └── auth.py
│
├── infrastructure/           # Infrastructure Layer
│   ├── repositories/         # Repository implementations
│   │   └── user_repository_impl.py
│   └── external_services/   # External service implementations
│       ├── ai_service_impl.py
│       └── auth_service_impl.py
│
├── presentation/             # Presentation Layer
│   ├── controllers/          # FastAPI controllers
│   │   ├── user_controller.py
│   │   └── conversation_controller.py
│   ├── guards/               # Authentication guards
│   │   └── auth_guard.py
│   └── middleware/           # Custom middleware
│       ├── cors_middleware.py
│       └── logging_middleware.py
│
├── cross_cutting/            # Cross-Cutting Concerns
│   ├── exception_filters/    # Global exception handlers
│   │   └── global_exception_handler.py
│   ├── mappers/              # Data mappers
│   │   └── user_mapper.py
│   └── pipes/               # Validation pipes
│       └── validation_pipe.py
│
├── tests/                    # Test suite
│   ├── unit/                 # Unit tests
│   └── integration/         # Integration tests
│
├── main.py                   # Application entry point
├── pyproject.toml           # Project configuration
├── .env.example             # Environment variables template
└── README.md                # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- [UV](https://github.com/astral-sh/uv) package manager (recommended) or pip
- OpenAI API key (optional, for AI features)

### Installation

1. **Clone the repository:**
   ```bash
   git clone git@github.com:srikanthgr/fastapi-clean-architecture-template.git
   cd fastapi-clean-architecture-template
   ```

2. **Install dependencies:**
   ```bash
   # Using UV (recommended)
   uv sync --extra dev
   
   # Or using pip
   pip install -e ".[dev]"
   ```

3. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env and add your configuration
   ```

4. **Run the application:**
   ```bash
   # Using UV
   uv run uvicorn main:app --reload
   
   # Or using uvicorn directly
   uvicorn main:app --reload
   ```

5. **Access the API:**
   - API Documentation: http://localhost:8000/docs
   - Alternative Docs: http://localhost:8000/redoc
   - Health Check: http://localhost:8000/health

## 📚 Key Features

### ✅ Clean Architecture Principles

- **Dependency Inversion**: Inner layers don't depend on outer layers
- **Separation of Concerns**: Each layer has a single responsibility
- **Interface Segregation**: Dependencies are injected through interfaces
- **Testability**: Easy to mock dependencies for unit testing

### ✅ Production-Ready Features

- **Dependency Injection**: Centralized DI container
- **Authentication & Authorization**: JWT-based auth with guards
- **Error Handling**: Global exception handlers
- **Logging**: Structured logging middleware
- **CORS**: Configurable CORS middleware
- **Validation**: Pydantic-based request/response validation

### ✅ Developer Experience

- **Type Hints**: Full type coverage with mypy
- **Code Quality**: Pre-configured with ruff, black, isort
- **Testing**: pytest with coverage reporting
- **Documentation**: Comprehensive docstrings and API docs

## 🎯 API Endpoints

| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|----------------|
| `GET` | `/` | API information | ❌ |
| `GET` | `/health` | Health check | ❌ |
| `POST` | `/users/` | Create new user | ❌ |
| `POST` | `/users/login` | User login | ❌ |
| `GET` | `/users/me` | Get current user | ✅ |
| `GET` | `/users/{user_id}` | Get user by ID | ✅ |
| `GET` | `/users/` | List all users | ✅ |

## 🧪 Testing

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov

# Run specific test file
uv run pytest tests/unit/domain/test_entities.py

# Run integration tests
uv run pytest tests/integration/
```

## 🔧 Development

### Code Quality

```bash
# Format code
uv run ruff format .

# Lint code
uv run ruff check . --fix

# Type checking
uv run mypy .

# Security scanning
uv run bandit -r .
```

### Pre-commit Hooks

```bash
# Install pre-commit hooks
uv run pre-commit install
```

## 📖 Architecture Layers

### Domain Layer

The core business logic, independent of frameworks and databases:

- **Entities**: Core business objects (`User`, `Conversation`, `Message`)
- **Value Objects**: Immutable data containers (`Token`, `UserCredentials`)
- **Repository Interfaces**: Abstract contracts for data access

### Application Layer

Business use cases and service interfaces:

- **Use Cases**: Business operations (`CreateUserUseCase`, `AuthenticateUserUseCase`)
- **Service Interfaces**: Contracts for external services (`AuthService`, `AIService`)

### Infrastructure Layer

External implementations and dependencies:

- **Repository Implementations**: Concrete data access (`InMemoryUserRepository`)
- **External Services**: Third-party integrations (`OpenAIService`, `SimpleAuthService`)

### Presentation Layer

API endpoints and HTTP handling:

- **Controllers**: Request/response handling (`UserController`)
- **Guards**: Authentication and authorization (`AuthGuard`)
- **Middleware**: Cross-cutting HTTP concerns (`CORS`, `Logging`)

### Cross-Cutting Concerns

Shared functionality across layers:

- **Mappers**: Data transformation between layers
- **Pipes**: Data validation and processing
- **Exception Filters**: Global error handling

## 🔄 Dependency Flow

```
Presentation → Application → Domain ← Infrastructure
```

- **Presentation** depends on **Application**
- **Application** depends on **Domain**
- **Infrastructure** implements **Domain** interfaces
- **Cross-Cutting** is used by all layers

## 📝 Environment Variables

Create a `.env` file with the following variables:

```env
# OpenAI Configuration (Optional)
OPENAI_API_KEY=your_openai_api_key_here

# JWT Configuration
JWT_SECRET_KEY=your_jwt_secret_key_here
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# Application Configuration
DEBUG=True
ENVIRONMENT=development
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- Architecture inspired by [Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html) principles
- Template structure based on best practices for FastAPI applications

---

**Built with ❤️ using FastAPI and Clean Architecture principles!**
