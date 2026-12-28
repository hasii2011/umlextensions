```mermaid
classDiagram
    direction RL
    %% Links follow
    class ClassWithFields { 
        <<type>>
        -str privateField
        +int publicField
        #float protectedField
        +bool fieldNoDefaultValue
        - fieldNoType
        - fieldNoTypeNoDefaultValue
    }
```
