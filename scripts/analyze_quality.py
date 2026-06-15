#!/usr/bin/env python3
import json
import glob
from pathlib import Path

def analyze_dataset(file_path: str):
    with open(file_path, 'r') as f:
        data = json.load(f)
        
    facts = data.get('facts', [])
    questions = data.get('questions', [])
    examples = data.get('examples', [])
    
    total_facts = len(facts)
    if total_facts == 0:
        return None
        
    # Generic vs Technical
    generic_count = 0
    for f in facts:
        text = f.get('text', '')
        if "Synthetic" in text or len(text) < 40 or "This principle forms" in text:
            generic_count += 1
            
    generic_pct = (generic_count / total_facts) * 100
    technical_pct = 100 - generic_pct
    
    # Repetition
    unique_facts = set(f.get('text', '') for f in facts)
    repetition_pct = ((total_facts - len(unique_facts)) / total_facts) * 100
    
    # Fact length
    avg_fact_length = sum(len(f.get('text', '')) for f in facts) / total_facts
    
    # Question quality score
    # A simple heuristic: out of 10. +4 for having 4 choices, +4 for having a blank '_______', +2 for distractor variety.
    q_score_total = 0
    for q in questions:
        score = 0
        if len(q.get('choices', [])) == 4:
            score += 4
        if "_______" in q.get('question', ''):
            score += 4
        unique_choices = set(c.lower() for c in q.get('choices', []))
        if len(unique_choices) == 4:
            score += 2
        q_score_total += score
        
    avg_q_score = q_score_total / len(questions) if questions else 0
    
    return {
        "subject": data.get('subject'),
        "generic_pct": generic_pct,
        "technical_pct": technical_pct,
        "repetition_pct": repetition_pct,
        "avg_fact_length": avg_fact_length,
        "avg_q_score": avg_q_score
    }

def main():
    files = glob.glob("data/datasets/*.json")
    results = []
    
    for f in files:
        if "test" in f or "_" == Path(f).name[0]: continue
        res = analyze_dataset(f)
        if res:
            results.append(res)
            
    if not results:
        print("No datasets found to analyze.")
        return
        
    avg_gen = sum(r['generic_pct'] for r in results) / len(results)
    avg_tech = sum(r['technical_pct'] for r in results) / len(results)
    avg_rep = sum(r['repetition_pct'] for r in results) / len(results)
    avg_len = sum(r['avg_fact_length'] for r in results) / len(results)
    avg_q = sum(r['avg_q_score'] for r in results) / len(results)
    
    print("# Dataset Quality Metrics Report")
    print("--------------------------------")
    print(f"Generic Content:       {avg_gen:.1f}%")
    print(f"Technical Content:     {avg_tech:.1f}%")
    print(f"Repetition:            {avg_rep:.1f}%")
    print(f"Average Fact Length:   {avg_len:.1f} characters")
    print(f"Question Quality:      {avg_q:.1f} / 10.0")

if __name__ == "__main__":
    main()
