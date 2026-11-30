import os, random, tempfile, unittest
from src.data_generator import generate_integer_file
from src.external_sort import external_merge_sort
from src.disk_btree import DiskBTree

class ExternalMemoryTests(unittest.TestCase):
    def test_external_sort_order_and_count(self):
        with tempfile.TemporaryDirectory() as folder:
            source, target = os.path.join(folder, "in.txt"), os.path.join(folder, "out.txt")
            generate_integer_file(source, 250, seed=8)
            info = external_merge_sort(source, target, chunk_size=13)
            values = [int(line) for line in open(target)]
            self.assertEqual(len(values), 250)
            self.assertEqual(values, sorted(values))
            self.assertEqual(info["records"], 250)

    def test_btree_insert_search_and_reopen(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "tree.bin")
            keys = list(range(120))
            random.Random(4).shuffle(keys)
            with DiskBTree(path, degree=3, reset=True) as tree:
                for key in keys:
                    tree.insert(key, f"item-{key}")
                for key in keys:
                    self.assertEqual(tree.search(key), f"item-{key}")
                self.assertIsNone(tree.search(999))
            with DiskBTree(path, degree=3) as tree:
                self.assertEqual(tree.search(55), "item-55")

if __name__ == "__main__":
    unittest.main()
