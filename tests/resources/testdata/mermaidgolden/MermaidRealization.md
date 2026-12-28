```mermaid
classDiagram
    direction RL
    %% Links follow
    DiagramElement ..|> IResizable
    class IResizable { 
        <<interface>>
        + setSize(int size)
        +int getMinimumSize()
    }
    class DiagramElement { 
    }
```
