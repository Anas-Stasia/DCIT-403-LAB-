# Team System Architecture

## Functionalities and grouping

| Functionality | Data | Campus Info Agent |
|---|---|---|
| Retrieve department facts | Fictional facts | High |
| Maintain conversation context | Conversation history | High |
| Answer office/contact questions | Fictional facts | High |
| Answer timetable questions | Fictional facts | High |
| Redirect unsupported requests | Conversation context | High |

One agent is sufficient because all functionalities share the same facts and
conversation state. Splitting them would increase message overhead without a
real separation of expertise or permissions.

## System overview

```mermaid
flowchart LR
    Student -->|question| CampusInfoAgent
    CampusInfoAgent -->|read| Facts[(Fictional facts)]
    CampusInfoAgent -->|read/write| History[(Conversation history)]
    CampusInfoAgent -->|text reply| Student
    CampusInfoAgent -->|handoff| DepartmentOffice
```

## Agent descriptor

- Name: Campus Info Agent
- Description: Answers department questions from fictional facts.
- Goals: Answer office/contact questions, timetable questions and redirect unsupported requests.
- Percepts: Student messages, conversation history and fact lookup results.
- Actions: Retrieve facts, send text replies and hand off to the department office.
- Data used: Fictional facts and conversation history.
- Interactions: Student and department office.
- Cardinality: 1.

## Normal interaction

```mermaid
sequenceDiagram
    participant Student
    participant CampusInfoAgent
    participant Facts
    Student->>CampusInfoAgent: request: office location
    CampusInfoAgent->>Facts: request: retrieve office fact
    Facts-->>CampusInfoAgent: inform: Room 101
    CampusInfoAgent-->>Student: inform: location and hours
```

## Failure interaction

```mermaid
sequenceDiagram
    participant Student
    participant CampusInfoAgent
    participant DepartmentOffice
    Student->>CampusInfoAgent: request: register for DCIT 403
    alt unsupported action
        CampusInfoAgent->>DepartmentOffice: request: human handoff
        DepartmentOffice-->>CampusInfoAgent: inform: human handles registration
        CampusInfoAgent-->>Student: inform: contact department office
    end
```
