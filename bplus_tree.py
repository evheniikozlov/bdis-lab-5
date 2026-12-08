from bisect import bisect_left, bisect_right

from name_hash import hash_to_word, name_hash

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

    def split_internal(self, node):
        middle = len(node.keys) // 2
        separator = node.keys[middle]
        right = Node(is_leaf=False)
        right.keys = node.keys[middle + 1:]
        right.children = node.children[middle + 1:]
        node.keys = node.keys[:middle]
        node.children = node.children[:middle + 1]
        return separator, right

    def insert_into(self, node, key, name, phone):
        if node.is_leaf:
            i = bisect_left(node.keys, key)
            if i < len(node.keys) and node.keys[i] == key:
                node.values[i]["phones"].append(phone)
                return None
            node.keys.insert(i, key)
            node.values.insert(i, {"name": name, "phones": [phone]})
        else:
            i = bisect_right(node.keys, key)
            split = self.insert_into(node.children[i], key, name, phone)
            if split is None:
                return None
            separator, right = split
            node.keys.insert(i, separator)
            node.children.insert(i + 1, right)
        if len(node.keys) < self.order:
            return None
        if node.is_leaf:
            return self.split_leaf(node)
        return self.split_internal(node)

    def insert(self, name, phone):
        key = name_hash(name)

        if self.is_full_for(key):
            raise OverflowError(f"дерево заповнене, не вдалося вставити {name!r}")
        
        split = self.insert_into(self.root, key, name, phone)
        if split is not None:
            separator, right = split
            new_root = Node(is_leaf=False)
            new_root.keys = [separator]
            new_root.children = [self.root, right]
            self.root = new_root

    def is_full_for(self, key):
        node = self.root
        path = [node]
        while not node.is_leaf:
            node = node.children[bisect_right(node.keys, key)]
            path.append(node)
        return (
            len(path) == self.max_depth
            and key not in node.keys
            and all(len(step.keys) == self.order - 1 for step in path)
        )
    
    def borrow_from_left(self, parent, i):
        child = parent.children[i]
        left = parent.children[i - 1]
        if child.is_leaf:
            child.keys.insert(0, left.keys.pop())
            child.values.insert(0, left.values.pop())
            parent.keys[i - 1] = child.keys[0]
        else:
            child.keys.insert(0, parent.keys[i - 1])
            parent.keys[i - 1] = left.keys.pop()
            child.children.insert(0, left.children.pop())

    def borrow_from_right(self, parent, i):
        child = parent.children[i]
        right = parent.children[i + 1]
        if child.is_leaf:
            child.keys.append(right.keys.pop(0))
            child.values.append(right.values.pop(0))
            parent.keys[i] = right.keys[0]
        else:
            child.keys.append(parent.keys[i])
            parent.keys[i] = right.keys.pop(0)
            child.children.append(right.children.pop(0))

    def min_keys(self, node):
        if node.is_leaf:
            return self.order // 2
        return (self.order + 1) // 2 - 1

    def merge(self, parent, i):
        left = parent.children[i]
        right = parent.children[i + 1]
        if left.is_leaf:
            left.keys.extend(right.keys)
            left.values.extend(right.values)
            left.next = right.next
        else:
            left.keys.append(parent.keys[i])
            left.keys.extend(right.keys)
            left.children.extend(right.children)
        parent.keys.pop(i)
        parent.children.pop(i + 1)

    def fix_child(self, parent, i):
        children = parent.children
        if i > 0 and len(children[i - 1].keys) > self.min_keys(children[i - 1]):
            self.borrow_from_left(parent, i)
        elif i < len(parent.keys) and len(children[i + 1].keys) > self.min_keys(children[i + 1]):
            self.borrow_from_right(parent, i)
        elif i > 0:
            self.merge(parent, i - 1)
        else:
            self.merge(parent, i)

    def delete_from(self, node, key):
        if node.is_leaf:
            i = bisect_left(node.keys, key)
            if i == len(node.keys) or node.keys[i] != key:
                return False
            node.keys.pop(i)
            node.values.pop(i)
            return True
        i = bisect_right(node.keys, key)
        child = node.children[i]
        found = self.delete_from(child, key)
        if len(child.keys) < self.min_keys(child):
            self.fix_child(node, i)
        return found

    def delete(self, name):
        found = self.delete_from(self.root, name_hash(name))
        if not self.root.is_leaf and len(self.root.keys) == 0:
            self.root = self.root.children[0]
        return found

    def show(self):
        level = [self.root]
        while level:
            boxes = []
            next_level = []
            for node in level:
                words = [hash_to_word(key) for key in node.keys]
                boxes.append("[" + " ".join(words) + "]")
                next_level.extend(node.children)
            print("  ".join(boxes))
            level = next_level