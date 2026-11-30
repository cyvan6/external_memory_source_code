"""Chunk-based external merge sort for integer records."""
from __future__ import annotations
import heapq
import os
import tempfile
from pathlib import Path
from typing import Iterable

def generate_sorted_runs(input_path: str, chunk_size: int, temp_dir: str) -> list[str]:
    if chunk_size < 1:
        raise ValueError("chunk_size must be at least 1")
    Path(temp_dir).mkdir(parents=True, exist_ok=True)
    run_paths = []
    with open(input_path, "r", encoding="utf-8") as source:
        run_number = 0
        while True:
            chunk = []
            for _ in range(chunk_size):
                line = source.readline()
                if not line:
                    break
                chunk.append(int(line.strip()))
            if not chunk:
                break
            chunk.sort()
            run_path = os.path.join(temp_dir, f"run_{run_number:05d}.txt")
            with open(run_path, "w", encoding="utf-8") as run_file:
                run_file.writelines(f"{value}\n" for value in chunk)
            run_paths.append(run_path)
            run_number += 1
    return run_paths

def merge_runs(run_paths: list[str], output_path: str) -> int:
    """K-way merge sorted run files using a min-heap; return number of records."""
    open_files = []
    heap = []
    count = 0
    try:
        for run_id, path in enumerate(run_paths):
            file_obj = open(path, "r", encoding="utf-8")
            open_files.append(file_obj)
            line = file_obj.readline()
            if line:
                heapq.heappush(heap, (int(line.strip()), run_id))
        with open(output_path, "w", encoding="utf-8") as output:
            while heap:
                value, run_id = heapq.heappop(heap)
                output.write(f"{value}\n")
                count += 1
                line = open_files[run_id].readline()
                if line:
                    heapq.heappush(heap, (int(line.strip()), run_id))
    finally:
        for file_obj in open_files:
            file_obj.close()
    return count

def external_merge_sort(input_path: str, output_path: str, chunk_size: int = 100_000,
                        temp_dir: str | None = None) -> dict:
    """Sort a text file without loading the complete file into memory."""
    created_temp = temp_dir is None
    if created_temp:
        temp_dir = tempfile.mkdtemp(prefix="external_sort_")
    try:
        runs = generate_sorted_runs(input_path, chunk_size, temp_dir)
        record_count = merge_runs(runs, output_path)
        return {"records": record_count, "initial_runs": len(runs), "chunk_size": chunk_size}
    finally:
        if created_temp:
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)
        elif temp_dir and os.path.isdir(temp_dir):
            # Keep caller-provided temp directory but remove generated run files.
            for name in os.listdir(temp_dir):
                if name.startswith("run_"):
                    os.remove(os.path.join(temp_dir, name))
