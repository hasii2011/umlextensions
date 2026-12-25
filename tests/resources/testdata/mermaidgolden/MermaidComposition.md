```mermaid
classDiagram
    direction RL
    %% Links follow
    Person "1" *-- "1" Heart : has
    Person "1" *-- "2" Hands : has
    class Person { 
    }
    class Heart { 
    }
    class Hands { 
    }
    note "A Person is composed of one Heart (1) and two Hands (2). 

Each Heart and each Hand belongs to exactly one Person (1). 

Because these are composition relationships, a Heart or Hand cannot be shared with another Person and does not exist independently of the Person that owns it."
```
