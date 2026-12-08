from bisect import bisect_left, bisect_right

from name_hash import name_hash


class Node:
    def __init__(self, is_leaf):
        self.is_leaf = is_leaf
        self.keys = []
        self.children = []
        self.values = []
        self.next = None


class BPlusTree:
    def __init__(self, order=4, max_depth=3):
        self.order = order
        self.max_depth = max_depth
        self.root = Node(is_leaf=True)

    def find_leaf(self, key):
        node = self.root
        while not node.is_leaf:
            i = bisect_right(node.keys, key)
            node = node.children[i]
        return node

    def search(self, name):
        key = name_hash(name)
        leaf = self.find_leaf(key)
        i = bisect_left(leaf.keys, key)
        if i < len(leaf.keys) and leaf.keys[i] == key:
            return leaf.values[i]
        return None
