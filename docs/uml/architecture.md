# Architecture and data model

## Components

```mermaid
flowchart LR
    browser["Web pages (web/)"] -->|HTTP and JSON| api["FastAPI (library/api.py)"]
    api --> logic["Library logic (library/)"]
    logic --> db[("SQLite")]
    api --> db
    github["GitHub Actions"] -->|test, then deploy| vercel["Vercel"]
```

## Database

```mermaid
erDiagram
    books ||--o{ loans : "is lent in"
    members ||--o{ loans : "takes"
    books ||--o{ reservations : "is reserved in"
    members ||--o{ reservations : "makes"
    loans ||--o| fines : "may have"

    books {
        int id PK
        text title
        text author
        int available
    }
    members {
        int id PK
        text name
    }
    loans {
        int id PK
        int book_id FK
        int member_id FK
        text loan_date
        text due_date
        text return_date
    }
    reservations {
        int id PK
        int book_id FK
        int member_id FK
        text reserved_date
        text status
    }
    fines {
        int id PK
        int loan_id FK
        int amount
        int paid
    }
```