```mermaid
classDiagram
    direction RL
    %% Links follow
    Author "1.*" o-- "0.*" Book : bibliography
    class Book { 
        + bogusExpert(unImportant)
    }
    class Author { 
        +bool amIEgotistical()
    }
    note "An Author has a bibliography that aggregates zero or more Books (0..*). 

Each Book is associated with one or more Authors (1..*). 

Because this is a shared aggregation, a Book can be
shared among multiple Authors and exists independently
of any single Author."
```
