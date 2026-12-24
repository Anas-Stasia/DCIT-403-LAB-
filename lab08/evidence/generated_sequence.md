```mermaid
sequenceDiagram
    participant Customer as Customer
    participant OrderAgent as OrderAgent
    participant KitchenAgent as KitchenAgent
    participant DispatchAgent as DispatchAgent
    Customer->>OrderAgent: request: {"item": "jollof"}
    OrderAgent->>KitchenAgent: request: {"action": "prepare", "item": "jollof"}
    KitchenAgent-->>DispatchAgent: inform: {"status": "ready", "preparation_minutes": "30"}
    DispatchAgent-->>Customer: inform: {"status": "rider_assigned", "rider": "Rider-01"}
```
