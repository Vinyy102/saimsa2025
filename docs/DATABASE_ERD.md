```mermaid
erDiagram
    SPORTS ||--o{ TEAMS : has
    SPORTS ||--o{ ADMINS : "sport admins"
    SPORTS ||--o{ VENUES : has
    TEAMS ||--o{ PLAYERS : has
    TEAMS }o--|| MATCHES : "home team"
    TEAMS }o--|| MATCHES : "away team"
    ADMINS ||--o{ ADMINS : "created by"
    ADMINS ||--o{ VENUES : creates
    VENUES ||--o{ MATCHES : hosts

    SPORTS {
        int id PK
        string name
        string code
        string description
        datetime created_at
    }

    TEAMS {
        int id PK
        string name
        string coach
        int sport_id FK
        datetime created_at
    }

    PLAYERS {
        int id PK
        string name
        string position
        int number
        int team_id FK
    }

    MATCHES {
        int id PK
        datetime date
        string location
        int home_team_id FK
        int away_team_id FK
        int home_score
        int away_score
        string status
        string stage
        string group_name
        int round_number
        string match_day
        boolean is_knockout
        int bracket_position
        boolean is_third_place
        int venue_id FK
    }

    ADMINS {
        int id PK
        string username
        string email
        string password_hash
        string admin_type
        int sport_id FK
        datetime created_at
        int created_by_id FK
    }

    VENUES {
        int id PK
        string name
        string location
        int capacity
        int matches_per_day
        time start_time
        time end_time
        boolean is_active
        datetime created_at
        int created_by_id FK
        int sport_id FK
    }
```