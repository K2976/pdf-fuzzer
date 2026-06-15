#!/usr/bin/env python3
import json
import random
import uuid
from pathlib import Path

SUBJECTS = [
    "Mathematics", "Physics", "Chemistry", "Biology", "Networking",
    "Cybersecurity", "Linux", "Programming", "Data Structures",
    "Algorithms", "Electronics", "Communication Systems", "SwiftUI",
    "Mobile Development"
]

VOCABULARY = {
    "Mathematics": ["Calculus", "Algebra", "Geometry", "Trigonometry", "Probability", "Statistics", "Differential Equations", "Matrix", "Vector", "Derivative", "Integral"],
    "Physics": ["Quantum Mechanics", "Relativity", "Thermodynamics", "Kinematics", "Electromagnetism", "Force", "Energy", "Mass", "Velocity", "Acceleration", "Momentum"],
    "Chemistry": ["Organic Chemistry", "Inorganic Chemistry", "Molecule", "Atom", "Reaction", "Catalyst", "Periodic Table", "Isotope", "Covalent Bond", "Ionic Bond", "Solution"],
    "Biology": ["Genetics", "Evolution", "Cellular Biology", "Anatomy", "DNA", "RNA", "Protein", "Enzyme", "Metabolism", "Mitochondria", "Photosynthesis"],
    "Networking": ["TCP/IP", "OSI Model", "Router", "Switch", "Subnet", "DNS", "DHCP", "BGP", "Latency", "Bandwidth", "Firewall", "VLAN", "Packet"],
    "Cybersecurity": ["Encryption", "Malware", "Phishing", "Firewall", "Zero-day", "Penetration Testing", "Cryptography", "RSA", "AES", "Hash", "Vulnerability", "Exploit"],
    "Linux": ["Kernel", "Shell", "Bash", "Process", "Daemon", "File System", "Permissions", "Symlink", "SSH", "Grep", "AWK", "Sed", "Systemd"],
    "Programming": ["Object-Oriented", "Functional Programming", "Variable", "Loop", "Function", "Class", "Inheritance", "Polymorphism", "Recursion", "Compiler", "Interpreter"],
    "Data Structures": ["Array", "Linked List", "Stack", "Queue", "Hash Table", "Tree", "Graph", "Heap", "Trie", "B-Tree", "Set", "Map"],
    "Algorithms": ["Sorting", "Searching", "Dynamic Programming", "Greedy Algorithm", "Divide and Conquer", "Backtracking", "Graph Traversal", "Dijkstra", "A*", "QuickSort", "MergeSort"],
    "Electronics": ["Resistor", "Capacitor", "Inductor", "Transistor", "Diode", "Op-Amp", "Microcontroller", "PCB", "Voltage", "Current", "Impedance"],
    "Communication Systems": ["Modulation", "Demodulation", "Bandwidth", "Signal-to-Noise Ratio", "Multiplexing", "Antenna", "Transmitter", "Receiver", "AM/FM", "Digital Signal", "Encoding"],
    "SwiftUI": ["View", "State", "Binding", "Modifier", "VStack", "HStack", "ZStack", "ObservableObject", "Environment", "Animation", "Transition", "GeometryReader"],
    "Mobile Development": ["Activity", "Fragment", "Intent", "Lifecycle", "UI Thread", "Async", "Permissions", "SQLite", "Push Notification", "REST API", "Responsive Design"]
}

ADJECTIVES = ["fundamental", "critical", "essential", "important", "complex", "advanced", "basic", "modern", "classical", "theoretical", "practical"]
VERBS = ["analyzes", "computes", "evaluates", "transforms", "models", "simulates", "processes", "optimizes", "implements", "structures"]
NOUNS = ["system", "framework", "architecture", "paradigm", "methodology", "algorithm", "technique", "approach", "mechanism"]

def generate_id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:8]}"

def gen_facts(subject, terms, count):
    facts = []
    for _ in range(count):
        term1, term2 = random.sample(terms, 2)
        adj = random.choice(ADJECTIVES)
        verb = random.choice(VERBS)
        noun = random.choice(NOUNS)
        templates = [
            f"The concept of {term1} is {adj} to understanding the {noun} of {subject}.",
            f"In {subject}, {term1} {verb} the underlying {noun} of {term2}.",
            f"A {adj} property of {term1} is its relationship with {term2}.",
            f"Early developments in {subject} relied heavily on the {noun} of {term1}.",
            f"{term1} provides a {adj} framework for analyzing {term2} in {subject}."
        ]
        facts.append({
            "id": generate_id(f"{subject[:3].lower()}-fact"),
            "text": random.choice(templates),
            "source": f"{subject} Fundamentals"
        })
    return facts

def gen_examples(subject, terms, count):
    examples = []
    for _ in range(count):
        term = random.choice(terms)
        adj = random.choice(ADJECTIVES)
        noun = random.choice(NOUNS)
        examples.append({
            "id": generate_id(f"{subject[:3].lower()}-ex"),
            "title": f"Applying {term} to a {adj.title()} {noun.title()}",
            "content": f"Step 1: Identify the {term} requirements.\nStep 2: Apply the standard {adj} formula.\nStep 3: Evaluate the {noun} outcome.",
            "explanation": f"This demonstrates how {term} is utilized within a practical {subject} context, ensuring a robust {noun}."
        })
    return examples

def gen_questions(subject, terms, count):
    questions = []
    for _ in range(count):
        term = random.choice(terms)
        other_terms = random.sample(terms, 3) if len(terms) >= 3 else ["A", "B", "C"]
        choices = [term] + other_terms
        random.shuffle(choices)
        questions.append({
            "id": generate_id(f"{subject[:3].lower()}-q"),
            "question": f"Which of the following is most closely related to the {random.choice(ADJECTIVES)} study of {term}?",
            "choices": choices,
            "answer": term
        })
    return questions

def gen_sections(subject, terms, count, prefix="sec", difficulty="beginner", kind="standard"):
    sections = []
    for _ in range(count):
        term = random.choice(terms)
        adj = random.choice(ADJECTIVES)
        if kind == "glossary":
            title = f"Definition: {term}"
            body = f"{term} refers to a {adj} concept in {subject}. It is widely used to analyze and construct robust systems."
        elif kind == "summary":
            title = f"Summary of {term}"
            body = f"In summary, {term} represents a critical milestone in {subject}. Understanding its {adj} nature is vital for mastery."
        else:
            title = f"Introduction to {term}"
            body = f"The study of {term} involves {adj} techniques. As an essential part of {subject}, it interacts with numerous other concepts to form a cohesive theory."
        
        sections.append({
            "id": generate_id(f"{subject[:3].lower()}-{prefix}"),
            "title": title,
            "body": body,
            "difficulty": difficulty
        })
    return sections

def gen_callouts(subject, terms, count, type_name):
    callouts = []
    for _ in range(count):
        term = random.choice(terms)
        if type_name == "tip":
            text = f"Pro Tip: When working with {term}, always double-check your initial assumptions."
        elif type_name == "warning":
            text = f"Common Mistake: Do not confuse {term} with similar concepts in {subject}. This leads to cascading errors."
        else:
            text = f"Note that {term} behaves differently under extreme edge cases."
            
        callouts.append({
            "id": generate_id(f"{subject[:3].lower()}-call"),
            "type": type_name,
            "text": text
        })
    return callouts

def gen_tables(subject, terms, count):
    tables = []
    for _ in range(count):
        term = random.choice(terms)
        tables.append({
            "id": generate_id(f"{subject[:3].lower()}-tbl"),
            "title": f"Comparison of {term} Characteristics",
            "headers": ["Property", "Value A", "Value B"],
            "rows": [
                ["Complexity", "High", "Low"],
                ["Efficiency", "Moderate", "High"],
                ["Scalability", "Excellent", "Poor"],
                ["Reliability", "Stable", "Variable"],
                ["Cost", "Expensive", "Cheap"]
            ]
        })
    return tables

def generate_subject_dataset(subject: str) -> dict:
    terms = VOCABULARY.get(subject, [subject, "Concept", "Theory"])
    
    # 1000 facts
    facts = gen_facts(subject, terms, 1000)
    # 500 examples
    examples = gen_examples(subject, terms, 500)
    # 300 questions
    questions = gen_questions(subject, terms, 300)
    
    # 200 glossary + 100 summaries + 50 general sections
    glossary = gen_sections(subject, terms, 200, prefix="glos", kind="glossary")
    summaries = gen_sections(subject, terms, 100, prefix="sum", kind="summary")
    general = gen_sections(subject, terms, 50, prefix="sec", kind="standard")
    sections = glossary + summaries + general
    
    # 200 generic callouts + 200 tips + 200 mistakes
    callout_general = gen_callouts(subject, terms, 200, "note")
    callout_tips = gen_callouts(subject, terms, 200, "tip")
    callout_mistakes = gen_callouts(subject, terms, 200, "warning")
    callouts = callout_general + callout_tips + callout_mistakes
    
    # 100 tables
    tables = gen_tables(subject, terms, 100)
    
    return {
        "subject": subject,
        "version": "1.0.0",
        "sections": sections,
        "facts": facts,
        "examples": examples,
        "tables": tables,
        "questions": questions,
        "callouts": callouts,
        "diagrams": [] # Reuse existing or leave empty
    }

def main():
    out_dir = Path("data/datasets")
    out_dir.mkdir(parents=True, exist_ok=True)
    
    for subject in SUBJECTS:
        print(f"Generating dataset for {subject}...")
        dataset = generate_subject_dataset(subject)
        filename = subject.lower().replace(" ", "_") + ".json"
        out_path = out_dir / filename
        with open(out_path, "w") as f:
            json.dump(dataset, f, indent=2)
        print(f"  -> Saved to {out_path} ({dataset['total_items'] if 'total_items' in dataset else 'lots of'} items)")

if __name__ == "__main__":
    main()
