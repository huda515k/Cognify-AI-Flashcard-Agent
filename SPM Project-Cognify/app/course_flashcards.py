"""Course-specific flashcards generator."""

from typing import Dict, List, Any
from app.simple_models import DifficultyLevel


# Course-specific flashcards mapping
COURSE_FLASHCARDS: Dict[str, List[Dict[str, Any]]] = {
    "CS1002": [  # Programming Fundamentals
        {"front": "What is a variable in programming?", "back": "A named storage location that holds a value and can be changed during program execution", "difficulty": "easy", "tags": ["programming", "basics", "variables"]},
        {"front": "What is the difference between a compiler and an interpreter?", "back": "A compiler translates entire source code to machine code before execution, while an interpreter translates and executes code line by line", "difficulty": "medium", "tags": ["programming", "compilation", "interpretation"]},
        {"front": "What are the three basic control structures in programming?", "back": "Sequence (sequential execution), Selection (if/else), and Iteration (loops)", "difficulty": "easy", "tags": ["programming", "control-structures", "basics"]},
        {"front": "What is a function in programming?", "back": "A reusable block of code that performs a specific task and can be called with parameters", "difficulty": "easy", "tags": ["programming", "functions", "modularity"]},
        {"front": "What is the difference between pass by value and pass by reference?", "back": "Pass by value creates a copy of the variable, while pass by reference passes the memory address allowing modification of the original", "difficulty": "medium", "tags": ["programming", "parameters", "memory"]},
    ],
    "CS1004": [  # Object Oriented Programming
        {"front": "What are the four pillars of Object-Oriented Programming?", "back": "Encapsulation, Inheritance, Polymorphism, and Abstraction", "difficulty": "medium", "tags": ["oop", "principles", "concepts"]},
        {"front": "What is encapsulation?", "back": "The bundling of data and methods that operate on that data within a single unit (class), hiding internal details", "difficulty": "medium", "tags": ["oop", "encapsulation", "data-hiding"]},
        {"front": "What is inheritance in OOP?", "back": "A mechanism where a new class (child) inherits properties and methods from an existing class (parent)", "difficulty": "medium", "tags": ["oop", "inheritance", "reusability"]},
        {"front": "What is polymorphism?", "back": "The ability of objects of different classes to respond to the same method call in different ways", "difficulty": "hard", "tags": ["oop", "polymorphism", "flexibility"]},
        {"front": "What is the difference between a class and an object?", "back": "A class is a blueprint or template, while an object is an instance of that class created in memory", "difficulty": "easy", "tags": ["oop", "class", "object", "basics"]},
    ],
    "CS1005": [  # Discrete Structures
        {"front": "What is a set in discrete mathematics?", "back": "A collection of distinct objects, considered as an object in its own right", "difficulty": "easy", "tags": ["discrete-math", "sets", "basics"]},
        {"front": "What is a graph in discrete structures?", "back": "A collection of vertices (nodes) connected by edges (links)", "difficulty": "medium", "tags": ["discrete-math", "graphs", "data-structures"]},
        {"front": "What is mathematical induction?", "back": "A proof technique used to prove statements about natural numbers by showing the base case and the inductive step", "difficulty": "hard", "tags": ["discrete-math", "proofs", "induction"]},
        {"front": "What is a proposition in logic?", "back": "A declarative statement that is either true or false, but not both", "difficulty": "easy", "tags": ["discrete-math", "logic", "propositions"]},
    ],
    "CS2001": [  # Data Structures
        {"front": "What is the time complexity of accessing an element in an array?", "back": "O(1) - constant time, as arrays support direct indexing", "difficulty": "easy", "tags": ["data-structures", "arrays", "complexity"]},
        {"front": "What is the difference between a stack and a queue?", "back": "Stack is LIFO (Last In First Out), Queue is FIFO (First In First Out)", "difficulty": "easy", "tags": ["data-structures", "stack", "queue"]},
        {"front": "What is a binary tree?", "back": "A tree data structure where each node has at most two children, referred to as left and right", "difficulty": "medium", "tags": ["data-structures", "trees", "binary-tree"]},
        {"front": "What is the time complexity of binary search?", "back": "O(log n) - logarithmic time complexity", "difficulty": "medium", "tags": ["data-structures", "algorithms", "search", "complexity"]},
        {"front": "What is a hash table?", "back": "A data structure that maps keys to values using a hash function to compute an index", "difficulty": "medium", "tags": ["data-structures", "hashing", "tables"]},
    ],
    "CS2005": [  # Database Systems
        {"front": "What is a primary key in a database?", "back": "A unique identifier for each record in a table that cannot be null", "difficulty": "easy", "tags": ["database", "keys", "constraints"]},
        {"front": "What is normalization in database design?", "back": "The process of organizing data to reduce redundancy and improve data integrity", "difficulty": "medium", "tags": ["database", "normalization", "design"]},
        {"front": "What is SQL?", "back": "Structured Query Language - a programming language used to manage and manipulate relational databases", "difficulty": "easy", "tags": ["database", "sql", "query-language"]},
        {"front": "What is ACID in database transactions?", "back": "Atomicity, Consistency, Isolation, Durability - properties that guarantee reliable database transactions", "difficulty": "hard", "tags": ["database", "transactions", "acid"]},
        {"front": "What is a foreign key?", "back": "A field in one table that references the primary key of another table, establishing a relationship", "difficulty": "medium", "tags": ["database", "keys", "relationships"]},
    ],
    "CS2006": [  # Operating Systems
        {"front": "What is an operating system?", "back": "System software that manages computer hardware, software resources, and provides services for computer programs", "difficulty": "easy", "tags": ["operating-systems", "basics", "system-software"]},
        {"front": "What is a process in an operating system?", "back": "An instance of a program in execution, with its own memory space and resources", "difficulty": "medium", "tags": ["operating-systems", "processes", "multitasking"]},
        {"front": "What is virtual memory?", "back": "A memory management technique that uses secondary storage to extend available RAM", "difficulty": "medium", "tags": ["operating-systems", "memory", "virtual-memory"]},
        {"front": "What is a deadlock?", "back": "A situation where two or more processes are blocked forever, waiting for each other to release resources", "difficulty": "hard", "tags": ["operating-systems", "deadlock", "synchronization"]},
        {"front": "What is the difference between a process and a thread?", "back": "A process has its own memory space, while threads share memory within the same process", "difficulty": "medium", "tags": ["operating-systems", "processes", "threads"]},
    ],
    "CS2009": [  # Design and Analysis of Algorithms
        {"front": "What is Big O notation?", "back": "A mathematical notation describing the limiting behavior of a function, used to describe algorithm time/space complexity", "difficulty": "medium", "tags": ["algorithms", "complexity", "big-o"]},
        {"front": "What is the time complexity of merge sort?", "back": "O(n log n) - linearithmic time complexity", "difficulty": "medium", "tags": ["algorithms", "sorting", "complexity"]},
        {"front": "What is dynamic programming?", "back": "A method for solving complex problems by breaking them down into simpler subproblems and storing results", "difficulty": "hard", "tags": ["algorithms", "dynamic-programming", "optimization"]},
        {"front": "What is a greedy algorithm?", "back": "An algorithm that makes locally optimal choices at each step, hoping to find a global optimum", "difficulty": "medium", "tags": ["algorithms", "greedy", "optimization"]},
        {"front": "What is the difference between time complexity and space complexity?", "back": "Time complexity measures runtime, space complexity measures memory usage", "difficulty": "easy", "tags": ["algorithms", "complexity", "analysis"]},
    ],
    "CS3001": [  # Computer Networks
        {"front": "What is the OSI model?", "back": "Open Systems Interconnection model - a 7-layer framework for network communication", "difficulty": "medium", "tags": ["networks", "osi", "protocols"]},
        {"front": "What is TCP/IP?", "back": "Transmission Control Protocol/Internet Protocol - the suite of communication protocols used on the Internet", "difficulty": "medium", "tags": ["networks", "tcp-ip", "protocols"]},
        {"front": "What is the difference between TCP and UDP?", "back": "TCP is connection-oriented and reliable, UDP is connectionless and faster but unreliable", "difficulty": "medium", "tags": ["networks", "tcp", "udp", "protocols"]},
        {"front": "What is an IP address?", "back": "A unique numerical identifier assigned to each device on a network using IP protocol", "difficulty": "easy", "tags": ["networks", "ip", "addressing"]},
        {"front": "What is DNS?", "back": "Domain Name System - translates domain names to IP addresses", "difficulty": "easy", "tags": ["networks", "dns", "naming"]},
    ],
    "SE1001": [  # Introduction to Software Engineering
        {"front": "What is software engineering?", "back": "The application of engineering principles to the design, development, and maintenance of software", "difficulty": "easy", "tags": ["software-engineering", "basics", "definition"]},
        {"front": "What is the Software Development Life Cycle (SDLC)?", "back": "A process for planning, creating, testing, and deploying software applications", "difficulty": "medium", "tags": ["software-engineering", "sdlc", "process"]},
        {"front": "What are the main phases of SDLC?", "back": "Requirements, Design, Implementation, Testing, Deployment, Maintenance", "difficulty": "medium", "tags": ["software-engineering", "sdlc", "phases"]},
    ],
    "SE2001": [  # Software Requirements Engineering
        {"front": "What is a software requirement?", "back": "A description of what a system should do, its constraints, and quality attributes", "difficulty": "easy", "tags": ["requirements", "software-engineering", "specifications"]},
        {"front": "What is the difference between functional and non-functional requirements?", "back": "Functional requirements describe what the system does, non-functional describe how well it performs", "difficulty": "medium", "tags": ["requirements", "functional", "non-functional"]},
        {"front": "What is a use case?", "back": "A description of how a user interacts with a system to achieve a specific goal", "difficulty": "medium", "tags": ["requirements", "use-cases", "modeling"]},
    ],
    "SE2002": [  # Software Design and Architecture
        {"front": "What is software architecture?", "back": "The high-level structure of a software system, defining components and their relationships", "difficulty": "medium", "tags": ["architecture", "design", "structure"]},
        {"front": "What is design patterns?", "back": "Reusable solutions to commonly occurring problems in software design", "difficulty": "medium", "tags": ["design", "patterns", "reusability"]},
        {"front": "What is MVC architecture?", "back": "Model-View-Controller - a design pattern separating data (Model), UI (View), and logic (Controller)", "difficulty": "medium", "tags": ["architecture", "mvc", "patterns"]},
    ],
    "AI2002": [  # Artificial Intelligence
        {"front": "What is artificial intelligence?", "back": "The simulation of human intelligence in machines programmed to think and learn like humans", "difficulty": "easy", "tags": ["ai", "basics", "definition"]},
        {"front": "What is machine learning?", "back": "A subset of AI that enables systems to learn and improve from experience without explicit programming", "difficulty": "medium", "tags": ["ai", "machine-learning", "learning"]},
        {"front": "What is the difference between supervised and unsupervised learning?", "back": "Supervised uses labeled data, unsupervised finds patterns in unlabeled data", "difficulty": "medium", "tags": ["ai", "machine-learning", "types"]},
        {"front": "What is a neural network?", "back": "A computing system inspired by biological neural networks, consisting of interconnected nodes (neurons)", "difficulty": "hard", "tags": ["ai", "neural-networks", "deep-learning"]},
    ],
    "CS3002": [  # Information Security
        {"front": "What is cryptography?", "back": "The practice of secure communication in the presence of adversaries", "difficulty": "medium", "tags": ["security", "cryptography", "encryption"]},
        {"front": "What is the difference between symmetric and asymmetric encryption?", "back": "Symmetric uses one key, asymmetric uses a public-private key pair", "difficulty": "medium", "tags": ["security", "encryption", "keys"]},
        {"front": "What is a firewall?", "back": "A network security device that monitors and filters incoming/outgoing network traffic", "difficulty": "easy", "tags": ["security", "firewall", "networks"]},
        {"front": "What is SQL injection?", "back": "A code injection technique that exploits security vulnerabilities in database queries", "difficulty": "hard", "tags": ["security", "vulnerabilities", "databases"]},
    ],
    "MT1003": [  # Calculus and Analytical Geometry
        {"front": "What is a derivative?", "back": "The rate of change of a function with respect to a variable, representing the slope of the tangent line", "difficulty": "medium", "tags": ["calculus", "derivatives", "mathematics"]},
        {"front": "What is an integral?", "back": "The reverse process of differentiation, representing the area under a curve", "difficulty": "medium", "tags": ["calculus", "integrals", "mathematics"]},
        {"front": "What is the chain rule?", "back": "A formula for computing the derivative of a composition of functions", "difficulty": "hard", "tags": ["calculus", "derivatives", "rules"]},
    ],
    "MT1004": [  # Linear Algebra
        {"front": "What is a matrix?", "back": "A rectangular array of numbers, symbols, or expressions arranged in rows and columns", "difficulty": "easy", "tags": ["linear-algebra", "matrices", "basics"]},
        {"front": "What is a vector?", "back": "A quantity having both magnitude and direction, represented as an ordered list of numbers", "difficulty": "easy", "tags": ["linear-algebra", "vectors", "basics"]},
        {"front": "What is matrix multiplication?", "back": "A binary operation that produces a matrix from two matrices, following specific rules", "difficulty": "medium", "tags": ["linear-algebra", "matrices", "operations"]},
    ],
    "EE1005": [  # Digital Logic Design
        {"front": "What is a logic gate?", "back": "An electronic circuit that performs a logical operation on one or more binary inputs", "difficulty": "easy", "tags": ["digital-logic", "gates", "circuits"]},
        {"front": "What are the basic logic gates?", "back": "AND, OR, NOT, NAND, NOR, XOR, XNOR", "difficulty": "easy", "tags": ["digital-logic", "gates", "basics"]},
        {"front": "What is a flip-flop?", "back": "A circuit that stores one bit of information, used as a basic memory element", "difficulty": "medium", "tags": ["digital-logic", "flip-flops", "memory"]},
    ],
    "EE2003": [  # Computer Organization and Assembly Language
        {"front": "What is assembly language?", "back": "A low-level programming language that corresponds closely to machine code instructions", "difficulty": "medium", "tags": ["assembly", "low-level", "programming"]},
        {"front": "What is a CPU?", "back": "Central Processing Unit - the primary component that executes instructions and processes data", "difficulty": "easy", "tags": ["computer-organization", "cpu", "hardware"]},
        {"front": "What is the difference between RAM and ROM?", "back": "RAM is volatile and read-write, ROM is non-volatile and read-only", "difficulty": "easy", "tags": ["computer-organization", "memory", "storage"]},
    ],
}


def get_flashcards_for_courses(course_codes: List[str]) -> List[Dict[str, Any]]:
    """Get flashcards for a list of course codes."""
    flashcards = []
    for course_code in course_codes:
        if course_code in COURSE_FLASHCARDS:
            flashcards.extend(COURSE_FLASHCARDS[course_code])
    return flashcards


def get_all_course_codes() -> List[str]:
    """Get all available course codes."""
    return list(COURSE_FLASHCARDS.keys())

