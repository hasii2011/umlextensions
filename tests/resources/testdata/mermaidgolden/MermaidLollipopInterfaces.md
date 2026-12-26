```mermaid
classDiagram
    direction RL
    %% Links follow
    IWest ()-- NameA 
    IEast ()-- NameB 
    INorth ()-- NorthLollipopClass 
    ISouth ()-- SouthLollipopClass 
    IVeryLongWestInterface ()-- LongLollipopClass 
    IClassInterface ()-- ClassName1 
    class NameA { 
        - field
        + method()
    }
    class NameB { 
        - field
        + method()
    }
    class NorthLollipopClass { 
        - field
        + method()
    }
    class SouthLollipopClass { 
        - field
        + method()
    }
    class LongLollipopClass { 
        - field
        + method()
    }
    class ClassName1 { 
    }
```
