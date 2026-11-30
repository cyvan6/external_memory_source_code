
from __future__ import annotations
import os
import pickle
from dataclasses import dataclass
from typing import Optional

@dataclass
class Node:
    keys: list[int]
    values: list[str]
    children: list[Optional[int]]
    leaf: bool = True

class DiskBTree:
    def __init__(self, path: str, degree: int = 16, reset: bool = False):
        if degree < 2:
            raise ValueError("degree must be at least 2")
        self.path = path
        self.degree = degree
        self.max_keys = 2 * degree - 1
        self.page_reads = 0
        self.page_writes = 0
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        if reset or not os.path.exists(path) or os.path.getsize(path) == 0:
            self.file = open(path, "w+b")
            self.file.write(b"\\0" * 4096)  # reserved metadata area; nodes begin after this
            self.file.flush()
            self.root_offset = self._write_node(Node([], [], [], True))
            self._save_header()
        else:
            self.file = open(path, "r+b")
            self.file.seek(0)
            header = pickle.load(self.file)
            self.root_offset = header["root_offset"]
            self.degree = header["degree"]
            self.max_keys = 2 * self.degree - 1

    def _write_node(self, node: Node) -> int:
        self.file.seek(0, os.SEEK_END)
        offset = self.file.tell()
        pickle.dump(node, self.file, protocol=pickle.HIGHEST_PROTOCOL)
        self.file.flush()
        self.page_writes += 1
        return offset

    def _read_node(self, offset: int) -> Node:
        self.file.seek(offset)
        node = pickle.load(self.file)
        self.page_reads += 1
        return node

    def _save_header(self):
        # Header is stored at byte zero; node offsets are beyond it.
        self.file.seek(0)
        pickle.dump({"root_offset": self.root_offset, "degree": self.degree}, self.file,
                    protocol=pickle.HIGHEST_PROTOCOL)
        self.file.flush()

    def insert(self, key: int, value: str | None = None):
        value = str(key) if value is None else value
        root = self._read_node(self.root_offset)
        if key in root.keys:
            root.values[root.keys.index(key)] = value
            self.root_offset = self._write_node(root)
            self._save_header()
            return
        if len(root.keys) == self.max_keys:
            new_root = Node([], [], [self.root_offset], False)
            self.root_offset = self._write_node(new_root)
            self._split_child(new_root, 0)
            self.root_offset = self._write_node(new_root)
        self.root_offset = self._insert_nonfull(self.root_offset, key, value)
        self._save_header()

    def _split_child(self, parent: Node, index: int):
        child = self._read_node(parent.children[index])
        t = self.degree
        median_key = child.keys[t - 1]
        median_value = child.values[t - 1]
        right = Node(child.keys[t:], child.values[t:], child.children[t:] if not child.leaf else [],
                     child.leaf)
        left = Node(child.keys[:t-1], child.values[:t-1],
                    child.children[:t] if not child.leaf else [], child.leaf)
        left_offset = self._write_node(left)
        right_offset = self._write_node(right)
        parent.keys.insert(index, median_key)
        parent.values.insert(index, median_value)
        parent.children[index] = left_offset
        parent.children.insert(index + 1, right_offset)

    def _insert_nonfull(self, offset: int, key: int, value: str) -> int:
        node = self._read_node(offset)
        i = len(node.keys) - 1
        if node.leaf:
            node.keys.append(0)
            node.values.append("")
            while i >= 0 and key < node.keys[i]:
                node.keys[i + 1] = node.keys[i]
                node.values[i + 1] = node.values[i]
                i -= 1
            node.keys[i + 1] = key
            node.values[i + 1] = value
            return self._write_node(node)
        while i >= 0 and key < node.keys[i]:
            i -= 1
        i += 1
        child = self._read_node(node.children[i])
        if len(child.keys) == self.max_keys:
            self._split_child(node, i)
            if key > node.keys[i]:
                i += 1
            elif key == node.keys[i]:
                node.values[i] = value
                return self._write_node(node)
        node.children[i] = self._insert_nonfull(node.children[i], key, value)
        return self._write_node(node)

    def search(self, key: int) -> Optional[str]:
        offset = self.root_offset
        while offset is not None:
            node = self._read_node(offset)
            i = 0
            while i < len(node.keys) and key > node.keys[i]:
                i += 1
            if i < len(node.keys) and key == node.keys[i]:
                return node.values[i]
            if node.leaf:
                return None
            offset = node.children[i]
        return None

    def close(self):
        self.file.seek(0)
        pickle.dump({"root_offset": self.root_offset, "degree": self.degree}, self.file,
                    protocol=pickle.HIGHEST_PROTOCOL)
        self.file.flush()
        self.file.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
