class Inventory:
    def __init__(self):
        self.items = {}

    def add(self, name, price, quantity=1):
        if name in self.items:
            self.items[name]["quantity"] += quantity
        else:
            self.items[name] = dict(price=price, quantity=quantity)

    def value(self):
        return sum(item["price"] * item["quantity"] for item in self.items.values())


def restock(inventory, names, quantity):
    for name in names:
        inventory.add(name, price=1.0, quantity=quantity)
    return inventory.value()


shop = Inventory()
shop.add("pen", 1.5, quantity=10)
print(restock(shop, ["pen", "pad"], quantity=5))
