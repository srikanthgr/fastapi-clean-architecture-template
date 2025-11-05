# Clean Architecture Diagram

## Layer Structure

```
┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                       │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────┐  │
│  │   Controllers   │  │     Guards      │  │ Middleware  │  │
│  │                 │  │                 │  │             │  │
│  │ • UserController│  │ • AuthGuard     │  │ • CORS      │  │
│  │ • ConvController│  │ • Authorization │  │ • Logging   │  │
│  └─────────────────┘  └─────────────────┘  └─────────────┘  │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                 CROSS-CUTTING CONCERNS                      │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────┐  │
│  │     Mappers     │  │      Pipes      │  │ Exceptions  │  │
│  │                 │  │                 │  │             │  │
│  │ • UserMapper    │  │ • ValidationPipe│  │ • Global    │  │
│  │ • DataTransform │  │ • DataProcessing│  │   Handler   │  │
│  └─────────────────┘  └─────────────────┘  └─────────────┘  │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                  APPLICATION LAYER                         │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────┐  │
│  │    Use Cases    │  │ Service Interfaces│  │   Services │  │
│  │                 │  │                 │  │             │  │
│  │ • CreateUser    │  │ • AuthService   │  │ • Business  │  │
│  │ • Authenticate  │  │ • AIService     │  │   Logic     │  │
│  │ • GetUser       │  │ • EmailService  │  │ • Orchestration│
│  └─────────────────┘  └─────────────────┘  └─────────────┘  │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                    DOMAIN LAYER                            │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────┐  │
│  │    Entities     │  │  Value Objects  │  │ Repositories│  │
│  │                 │  │                 │  │             │  │
│  │ • User          │  │ • Token         │  │ • UserRepo  │  │
│  │ • Conversation  │  │ • Credentials   │  │ • ConvRepo  │  │
│  │ • Message       │  │ • Pagination    │  │ • MessageRepo│
│  └─────────────────┘  └─────────────────┘  └─────────────┘  │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                 INFRASTRUCTURE LAYER                       │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────┐  │
│  │   Repositories  │  │ External Services│  │ Persistence │  │
│  │                 │  │                 │  │             │  │
│  │ • InMemoryRepo  │  │ • OpenAIService │  │ • Database  │  │
│  │ • SQLRepo       │  │ • AuthService   │  │ • Cache     │  │
│  │ • MongoRepo     │  │ • EmailService  │  │ • Files     │  │
│  └─────────────────┘  └─────────────────┘  └─────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## Dependency Flow

```
Client Request
      │
      ▼
┌─────────────┐
│   FastAPI   │
│   Router    │
└─────────────┘
      │
      ▼
┌─────────────┐
│ Middleware  │
│ (CORS, Log) │
└─────────────┘
      │
      ▼
┌─────────────┐
│  Guards     │
│ (Auth, Authz)│
└─────────────┘
      │
      ▼
┌─────────────┐
│ Controllers │
│ (HTTP Logic)│
└─────────────┘
      │
      ▼
┌─────────────┐
│  Use Cases  │
│ (Business)  │
└─────────────┘
      │
      ▼
┌─────────────┐
│  Services   │
│ (External)  │
└─────────────┘
      │
      ▼
┌─────────────┐
│Repositories │
│ (Data)      │
└─────────────┘
```

## Key Principles

1. **Dependency Inversion**: Inner layers don't depend on outer layers
2. **Separation of Concerns**: Each layer has a single responsibility
3. **Interface Segregation**: Dependencies are injected through interfaces
4. **Single Responsibility**: Each class has one reason to change
5. **Open/Closed**: Open for extension, closed for modification

## Benefits

- **Testability**: Each layer can be tested independently
- **Maintainability**: Changes in one layer don't affect others
- **Flexibility**: Easy to swap implementations
- **Scalability**: Clear structure supports team development
- **Independence**: Business logic is framework-agnostic
