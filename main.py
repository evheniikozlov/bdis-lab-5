from bplus_tree import BPlusTree


def names(records):
    return [record["name"] for record in records]


tree = BPlusTree()
people = ["Бойко", "Гнатюк", "Козлов", "Мельник", "Петренко", "Шевченко",
          "Андрієнко", "Дорошенко", "Зайцев", "Ярема", "Євтушенко"]
for number, name in enumerate(people):
    tree.insert(name, f"050-{number:03d}")

print("Дерево після вставки:")
tree.show()
print()
print("Пошук Козлов:", tree.search("Козлов"))
print("Пошук Левченко:", tree.search("Левченко"))
print("Після Зайцева:", names(tree.greater_than("Зайцев")))
print("Перед Зайцевим:", names(tree.less_than("Зайцев")))

for name in ["Мельник", "Козлов", "Бойко"]:
    tree.delete(name)
    print()
    print("Після видалення:", name)
    tree.show()