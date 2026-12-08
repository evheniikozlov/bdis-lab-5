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

    def greater_than(self, name):
        key = name_hash(name)
        leaf = self.find_leaf(key)
        i = bisect_right(leaf.keys, key)
        found = []
        while leaf is not None:
            found.extend(leaf.values[i:])
            leaf = leaf.next
            i = 0
        return found

    def less_than(self, name):
        key = name_hash(name)
        leaf = self.root
        while not leaf.is_leaf:
            leaf = leaf.children[0]
        found = []
        while leaf is not None:
            i = bisect_left(leaf.keys, key)
            found.extend(leaf.values[:i])
            if i < len(leaf.keys):
                break
            leaf = leaf.next
        return found

    def split_leaf(self, leaf):
        middle = len(leaf.keys) // 2
        right = Node(is_leaf=True)
        right.keys = leaf.keys[middle:]
        right.values = leaf.values[middle:]
        leaf.keys = leaf.keys[:middle]
        leaf.values = leaf.values[:middle]
        right.next = leaf.next
        leaf.next = right
        return right.keys[0], right