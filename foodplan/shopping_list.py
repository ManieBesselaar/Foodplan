from collections import defaultdict

class ShoppingList:
    def __init__(self, weekly_menu):
        self.weekly_menu = weekly_menu

    def generate_list(self):
        shopping_list = defaultdict(lambda: {"quantity": 0, "unit": ""})
        for recipe in self.weekly_menu:
            for ingredient in recipe.ingredients:
                name = ingredient['name']
                quantity = ingredient['quantity']
                unit = ingredient['unit']

                # This is a simplification. A more robust implementation would handle
                # unit conversions (e.g., grams to kilograms).
                if shopping_list[name]["unit"] and shopping_list[name]["unit"] != unit:
                    print(f"Warning: Incompatible units for {name}: {shopping_list[name]['unit']} and {unit}")

                shopping_list[name]["quantity"] += quantity
                shopping_list[name]["unit"] = unit

        return dict(shopping_list)
