# Sorting and Searching in External Memory

## Project overview
This Python project demonstrates how algorithms can process data stored on disk when it is too large to comfortably fit in main memory. It implements:
- **External Merge Sort:** reads a limited-size chunk, sorts it, writes sorted runs, then performs a k-way merge.
- **Disk-backed B-Tree:** stores serialized tree nodes in a file and follows byte-offset child pointers during search.

The implementation is an educational external-memory simulation. The benchmark limits in-memory sorting chunks, but the example datasets do not need to exceed the computer's physical RAM. For a true out-of-RAM test, increase the generated file size while keeping `--chunk-size` small and monitor memory use.

## Requirements
- Python 3.10 or newer
- No third-party packages required for the algorithms

## Run from the project folder
```bash
# Generate 100,000 random integers
python main.py generate --count 100000

# Sort the file using chunks of 10,000 records
python main.py sort --input data/random_numbers.txt --output data/sorted_numbers.txt --chunk-size 10000

# Run timing tests (defaults: 10k, 50k, 100k)
python main.py benchmark --sizes 10000 50000 100000 --chunk-size 5000
```

## Files
- `main.py` - command-line interface
- `src/external_sort.py` - chunked external merge sort
- `src/disk_btree.py` - disk-backed B-Tree index
- `src/data_generator.py` - reproducible random data generation
- `src/benchmark.py` - timing and verification
- `results/benchmark_results.csv` - measured results from the included run
- `report.docx` - project report
- `presentation.pptx` - presentation

## Algorithm notes
For `N` records and a memory chunk capacity of `M` records:
- Initial run generation uses approximately `O(N log M)` comparison work.
- The merge phase uses a heap and is approximately `O(N log R)`, where `R = ceil(N/M)` runs.
- External sorting's key practical cost is disk I/O; the implementation writes runs and reads them during merging.
- A B-Tree with minimum degree `t` holds at most `2t-1` keys per node. Its height is logarithmic, so a search visits a small number of disk pages in a balanced tree.

## Experimental notes
- Sort timings include run generation and merging, but exclude random-data generation.
- B-Tree build timing includes inserting all keys; search timing uses up to 1,000 successful random lookups.
- Page-read counts are measured by the B-Tree implementation. They are logical node reads, not operating-system physical disk reads (the OS may cache file data).
- Run the benchmark on your own computer before submitting if you need results from your hardware.
