```mermaid
classDiagram
    direction RL
    %% Links follow
    DiagramElement ..|> IResizable
    class IResizable { 
        <<interface>>
        + setSize(size)
        +int getMinimumSize()
    }
    class DiagramElement { 
    }
```
