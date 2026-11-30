"""Command-line entry point for the External Memory Algorithms project."""
import argparse, os
from pathlib import Path
from src.data_generator import generate_integer_file
from src.external_sort import external_merge_sort
from src.disk_btree import DiskBTree
from src.benchmark import run_benchmarks

def main():
    parser = argparse.ArgumentParser(description="External sorting and disk-based searching demo")
    sub = parser.add_subparsers(dest="command", required=True)
    gen = sub.add_parser("generate", help="generate a random integer file")
    gen.add_argument("--count", type=int, default=100000)
    gen.add_argument("--output", default="data/random_numbers.txt")
    sort = sub.add_parser("sort", help="externally sort an integer file")
    sort.add_argument("--input", default="data/random_numbers.txt")
    sort.add_argument("--output", default="data/sorted_numbers.txt")
    sort.add_argument("--chunk-size", type=int, default=10000)
    bench = sub.add_parser("benchmark", help="run benchmark sizes")
    bench.add_argument("--sizes", nargs="+", type=int, default=[10000, 50000, 100000])
    bench.add_argument("--chunk-size", type=int, default=5000)
    args = parser.parse_args()
    if args.command == "generate":
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        generate_integer_file(args.output, args.count)
        print(f"Generated {args.count} records at {args.output}")
    elif args.command == "sort":
        info = external_merge_sort(args.input, args.output, args.chunk_size)
        print(f"Sorted {info['records']} records using {info['initial_runs']} initial runs.")
    elif args.command == "benchmark":
        rows, path = run_benchmarks(args.sizes, "results", args.chunk_size)
        for row in rows:
            print(row)
        print(f"Results saved to {path}")

if __name__ == "__main__":
    main()
