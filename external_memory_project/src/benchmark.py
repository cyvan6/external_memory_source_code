"""Run sorting and disk B-Tree benchmarks and save CSV results."""
from __future__ import annotations
import csv, os, random, time, tempfile
from pathlib import Path
from .data_generator import generate_integer_file
from .external_sort import external_merge_sort
from .disk_btree import DiskBTree

def benchmark_one(size: int, output_dir: str, chunk_size: int = 5000, degree: int = 16):
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    input_path = os.path.join(output_dir, f"input_{size}.txt")
    sorted_path = os.path.join(output_dir, f"sorted_{size}.txt")
    index_path = os.path.join(output_dir, f"index_{size}.btree")
    generate_integer_file(input_path, size, seed=100 + size)

    start = time.perf_counter()
    sort_info = external_merge_sort(input_path, sorted_path, chunk_size)
    sort_seconds = time.perf_counter() - start

    # Use unique keys for the B-Tree experiment.
    keys = list(range(size))
    random.Random(200 + size).shuffle(keys)
    start = time.perf_counter()
    tree = DiskBTree(index_path, degree=degree, reset=True)
    for key in keys:
        tree.insert(key, f"record-{key}")
    build_seconds = time.perf_counter() - start
    reads_before = tree.page_reads
    writes_before = tree.page_writes

    search_keys = random.Random(300 + size).sample(range(size), min(size, 1000))
    start = time.perf_counter()
    found = sum(tree.search(key) is not None for key in search_keys)
    search_seconds = time.perf_counter() - start
    search_reads = tree.page_reads - reads_before
    search_writes = tree.page_writes - writes_before
    tree.close()

    # Verify sort order and B-Tree query correctness.
    previous = None
    sorted_count = 0
    with open(sorted_path, "r", encoding="utf-8") as f:
        for line in f:
            current = int(line)
            if previous is not None and current < previous:
                raise AssertionError("External sort output is not ordered")
            previous = current
            sorted_count += 1
    if sorted_count != size or found != len(search_keys):
        raise AssertionError("Benchmark verification failed")

    return {
        "records": size, "chunk_size": chunk_size, "initial_runs": sort_info["initial_runs"],
        "external_sort_seconds": round(sort_seconds, 6),
        "btree_build_seconds": round(build_seconds, 6),
        "btree_search_seconds": round(search_seconds, 6),
        "search_queries": len(search_keys), "successful_searches": found,
        "search_page_reads": search_reads, "build_page_writes": writes_before
    }

def run_benchmarks(sizes, output_dir, chunk_size=5000, degree=16):
    rows = [benchmark_one(size, output_dir, chunk_size, degree) for size in sizes]
    csv_path = os.path.join(output_dir, "benchmark_results.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return rows, csv_path

if __name__ == "__main__":
    rows, path = run_benchmarks([10000, 50000, 100000], "results")
    for row in rows:
        print(row)
    print(f"Saved: {path}")
