#!/usr/bin/env python3
import time
import tracemalloc
import json
import csv
import logging
from pathlib import Path
from collections import defaultdict
from itertools import combinations

from pdf_generator.core.orchestrator import GenerationOrchestrator, GenerationRequest
from pdf_generator.core.config import get_config
from pdf_generator.rendering.builder import PDFBuilder
from pdf_generator.content.mixer import DocumentOutline

logging.getLogger("pdf_generator").setLevel(logging.CRITICAL)

outlines_cache = {}

# Monkey patch PDFBuilder to intercept outlines
original_build = PDFBuilder.build

def patched_build(self, outline: DocumentOutline, *args, **kwargs):
    # Calculate hash to link it to the result later
    content_hash = outline.content_hash_value()
    outlines_cache[content_hash] = outline
    return original_build(self, outline, *args, **kwargs)

PDFBuilder.build = patched_build

def compute_jaccard(set1: set[str], set2: set[str]) -> float:
    if not set1 and not set2: return 1.0
    intersection = len(set1.intersection(set2))
    union = len(set1.union(set2))
    return intersection / union

def get_item_ids(outline: DocumentOutline) -> list[str]:
    ids = []
    for el in outline.ordered_elements:
        if hasattr(el.data, "id") and el.data.id:
            ids.append(el.data.id)
    return ids

def run_batch(size: int, output_dir: Path) -> dict:
    config = get_config()
    config.output_dir = output_dir
    orchestrator = GenerationOrchestrator(config=config)
    
    # We will pick a random subject or cycle through them
    subjects = orchestrator.get_available_subjects()
    if not subjects:
        subjects = ["cybersecurity"] # fallback
        
    print(f"\n--- Running Batch {size} ---")
    results = []
    document_items = {} # hash -> list of ids
    
    start_time = time.time()
    tracemalloc.start()
    
    for i in range(size):
        subject = subjects[i % len(subjects)]
        req = GenerationRequest(
            subject=subject,
            num_pages=5,
            author_mode="random"
        )
        try:
            res = orchestrator.generate(req)
            results.append(res)
            # Retrieve outline
            outline = outlines_cache.get(res.content_hash)
            if outline:
                document_items[res.content_hash] = get_item_ids(outline)
        except Exception as e:
            print(f"Error generating PDF {i}: {e}")
            
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    end_time = time.time()
    
    total_time = end_time - start_time
    
    # Disk usage
    total_disk = sum(f.stat().st_size for f in output_dir.glob("*.pdf")) if output_dir.exists() else 0
    
    # Analyze Diversity
    item_counts = defaultdict(int)
    total_slots = defaultdict(int)
    
    # Type tracking
    author_counts = defaultdict(int)
    title_counts = defaultdict(int)
    hash_counts = defaultdict(int)
    
    for res in results:
        author_counts[res.author] += 1
        title_counts[res.title] += 1
        hash_counts[res.content_hash] += 1
        
        items = document_items.get(res.content_hash, [])
        for item_id in items:
            item_type = item_id.split("-")[1] if "-" in item_id else "unknown"
            item_counts[item_id] += 1
            total_slots[item_type] += 1

    # Reuse rates (items used more than once / total unique items used)
    # Actually, a better metric is (Total usages - unique items) / Total usages
    def reuse_rate(counts):
        total_usages = sum(counts.values())
        unique_items = len(counts)
        return ((total_usages - unique_items) / total_usages * 100) if total_usages > 0 else 0.0

    # Categorize items
    sections, facts, examples, tables, glossaries = {}, {}, {}, {}, {}
    for i_id, count in item_counts.items():
        if "-sec" in i_id: sections[i_id] = count
        elif "-fact" in i_id: facts[i_id] = count
        elif "-ex" in i_id: examples[i_id] = count
        elif "-tbl" in i_id: tables[i_id] = count
        elif "-glos" in i_id: glossaries[i_id] = count
        
    # Similarity
    sets_list = [set(items) for items in document_items.values()]
    similarities = []
    max_sim = 0.0
    min_sim = 1.0
    
    if len(sets_list) > 1:
        # Sample combinations if size is too large to prevent MemoryError/Timeouts
        if len(sets_list) <= 100:
            pairs = list(combinations(sets_list, 2))
        else:
            # Sample 5000 random pairs for 1000 batch
            import random
            pairs = [(random.choice(sets_list), random.choice(sets_list)) for _ in range(5000)]
            
        for s1, s2 in pairs:
            if s1 is s2: continue
            sim = compute_jaccard(s1, s2)
            similarities.append(sim)
            if sim > max_sim: max_sim = sim
            if sim < min_sim: min_sim = sim
            
    avg_sim = sum(similarities) / len(similarities) if similarities else 0.0
    
    # Validation
    pass_count = sum(1 for r in results if r.validation.passed)
    meta_pass = 0
    privacy_pass = 0
    
    for r in results:
        meta = True
        priv = True
        for check in r.validation.checks:
            if check.name == "metadata" and not check.passed: meta = False
            if check.name == "privacy" and not check.passed: priv = False
        if meta: meta_pass += 1
        if priv: privacy_pass += 1

    def extract_word_count(val_res):
        for c in val_res.checks:
            if c.name == "extractable_text" and c.actual:
                try: return int(c.actual.split()[0])
                except: pass
        return 0

    metrics = {
        "batch_size": size,
        "performance": {
            "generation_time_s": total_time,
            "avg_speed_s_per_pdf": total_time / size if size > 0 else 0,
            "peak_memory_mb": peak / 1024 / 1024,
            "disk_usage_mb": total_disk / 1024 / 1024
        },
        "document": {
            "avg_page_count": sum(r.page_count for r in results) / size if size > 0 else 0,
            "avg_char_count": sum(r.char_count for r in results) / size if size > 0 else 0,
            "avg_word_count": sum(extract_word_count(r.validation) for r in results) / size if size > 0 else 0,
            "avg_quality_score": sum(r.quality_score for r in results) / size if size > 0 else 0
        },
        "diversity": {
            "duplicate_document_rate": reuse_rate(hash_counts),
            "title_reuse_rate": reuse_rate(title_counts),
            "author_reuse_rate": reuse_rate(author_counts),
            "section_reuse_rate": reuse_rate(sections),
            "fact_reuse_rate": reuse_rate(facts),
            "example_reuse_rate": reuse_rate(examples),
            "table_reuse_rate": reuse_rate(tables),
            "glossary_reuse_rate": reuse_rate(glossaries)
        },
        "similarity": {
            "avg_document_similarity": avg_sim * 100,
            "highest_similarity": max_sim * 100,
            "lowest_similarity": min_sim * 100
        },
        "validation": {
            "validation_pass_rate": (pass_count / size) * 100 if size > 0 else 0,
            "metadata_validation_rate": (meta_pass / size) * 100 if size > 0 else 0,
            "privacy_validation_rate": (privacy_pass / size) * 100 if size > 0 else 0
        }
    }
    
    return metrics, results

def main():
    out_dir_100 = Path("data/benchmark/batch_100")
    out_dir_100.mkdir(parents=True, exist_ok=True)
    out_dir_1000 = Path("data/benchmark/batch_1000")
    out_dir_1000.mkdir(parents=True, exist_ok=True)
    
    # 1. Run batches
    metrics_100, res_100 = run_batch(100, out_dir_100)
    metrics_1000, res_1000 = run_batch(1000, out_dir_1000)
    
    # 2. Output JSON
    report = {
        "timestamp": time.time(),
        "batch_100": metrics_100,
        "batch_1000": metrics_1000
    }
    with open("data/benchmark_report.json", "w") as f:
        json.dump(report, f, indent=2)
        
    # 3. Output CSV (just the document metadata for all 1100)
    all_results = res_100 + res_1000
    with open("data/benchmark_results.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "title", "author", "subject", "pages", "chars", "quality_score", "hash", "validation_passed"])
        for r in all_results:
            writer.writerow([r.document_id, r.title, r.author, r.subject, r.page_count, r.char_count, r.quality_score, r.content_hash, r.validation.passed])
            
    # 4. Create Human-Readable summary
    avg_sim = metrics_1000["similarity"]["avg_document_similarity"]
    pass_rate = metrics_1000["validation"]["validation_pass_rate"]
    dup_rate = metrics_1000["diversity"]["duplicate_document_rate"]
    
    if avg_sim < 15 and pass_rate > 99 and dup_rate == 0:
        verdict = "Production Ready"
    elif avg_sim < 30 and dup_rate < 5:
        verdict = "Needs Minor Diversity Improvements"
    else:
        verdict = "Needs Major Diversity Improvements"
        
    print("\n-----------------------------------------")
    print(f"Final Verdict: {verdict}")
    print("-----------------------------------------")
    print(f"Batch 1000 Avg Similarity: {avg_sim:.2f}%")
    print(f"Batch 1000 Duplicate Rate: {dup_rate:.2f}%")
    print(f"Batch 1000 Pass Rate:      {pass_rate:.2f}%")
    print("-----------------------------------------")
    
    # Write to a human readable file for the AI to pick up and format nicely
    with open("data/verdict.json", "w") as f:
        json.dump({"verdict": verdict}, f)

if __name__ == "__main__":
    main()
