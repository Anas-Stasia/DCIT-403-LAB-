# Lab 4 LangGraph Mermaid

```mermaid
graph TD
    START --> classify
    START --> sentiment
    classify --> join
    sentiment --> join
    join --> billing
    join --> network
    join --> account
    join --> other
    billing --> draft
    network --> draft
    account --> draft
    other --> draft
    draft --> check
    check -->|FAIL and revisions < 1| revise
    check -->|PASS or revision limit reached| END
    revise --> check
```
