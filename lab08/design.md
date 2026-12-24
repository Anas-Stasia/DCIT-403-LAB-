# Chop Bar Architectural Design

## Functionalities and agent grouping

| Functionality | Data used | Order Agent | Kitchen Agent | Dispatch Agent |
|---|---|---|---|---|
| Take order | orders, menu | High | - | - |
| Check menu | menu | High | - | - |
| Check stock | stock, orders | High | - | - |
| Estimate preparation time | orders, kitchen status | - | High | - |
| Assign rider | riders, orders | - | - | High |
| Track delivery | riders, orders | - | - | High |
| Handle complaint | orders | High | - | - |

The Order Agent groups menu, stock and order work because they share the
orders table and are used in sequence. The Kitchen Agent owns preparation
time, while Dispatch owns rider assignment and tracking. This grouping has
high cohesion within each agent and low coupling between them.

## System overview

```mermaid
flowchart LR
    Customer -->|request| OrderAgent
    OrderAgent -->|read/write| Menu[(Menu)]
    OrderAgent -->|read/write| Stock[(Stock)]
    OrderAgent -->|read/write| Orders[(Orders)]
    OrderAgent -->|request prepare| KitchenAgent
    KitchenAgent -->|read| Orders
    KitchenAgent -->|inform ready| DispatchAgent
    DispatchAgent -->|read/write| Riders[(Riders)]
    DispatchAgent -->|assign| Rider
    DispatchAgent -->|update| Customer
    KitchenStaff -->|update status| KitchenAgent
```

## Agent descriptors

### Order Agent

- Name: Order Agent
- Description: Accepts and validates customer orders.
- Goals: Take order, check menu, check stock and handle complaints.
- Percepts: Customer message and order/tool results.
- Actions: Validate order, create order and reply.
- Data used: Menu, stock and orders.
- Interactions: Sends prepare requests to Kitchen Agent.
- Cardinality: 1.

### Kitchen Agent

- Name: Kitchen Agent
- Description: Estimates preparation and reports readiness.
- Goals: Estimate preparation time and update kitchen status.
- Percepts: Prepare request and kitchen status.
- Actions: Estimate time and inform Dispatch Agent.
- Data used: Orders and kitchen status.
- Interactions: Receives from Order Agent and informs Dispatch Agent.
- Cardinality: 1.

### Dispatch Agent

- Name: Dispatch Agent
- Description: Assigns riders and tracks delivery.
- Goals: Assign rider and update delivery status.
- Percepts: Ready-to-delivery notification and rider availability.
- Actions: Assign rider and send tracking updates.
- Data used: Orders and riders.
- Interactions: Receives from Kitchen Agent and sends updates to customer.
- Cardinality: 1.

## Successful interaction

```mermaid
sequenceDiagram
    participant Customer
    participant OrderAgent
    participant KitchenAgent
    participant DispatchAgent
    Customer->>OrderAgent: request: place order
    OrderAgent->>KitchenAgent: request: prepare order
    KitchenAgent->>DispatchAgent: inform: order ready
    DispatchAgent->>Customer: inform: rider assigned
```

## Failure interaction

```mermaid
sequenceDiagram
    participant Customer
    participant OrderAgent
    participant KitchenAgent
    participant DispatchAgent
    Customer->>OrderAgent: request: place order
    alt item unavailable
        OrderAgent->>Customer: inform: unavailable item
    else item available
        OrderAgent->>KitchenAgent: request: prepare order
        KitchenAgent->>DispatchAgent: inform: order ready
        alt rider free
            DispatchAgent->>Customer: inform: rider assigned
        else no rider free
            DispatchAgent->>Customer: inform: retry later
        end
    end
```
