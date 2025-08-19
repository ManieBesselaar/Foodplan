import json

class Recipe:
    def __init__(self, name, portions, instructions=""):
        self.name = name
        self.portions = portions
        self.ingredients = []
        self.instructions = instructions

    def add_ingredient(self, name, quantity, unit):
        self.ingredients.append({"name": name, "quantity": quantity, "unit": unit})

    def total_weight(self):
        return sum(ingredient['quantity'] for ingredient in self.ingredients)

    def to_dict(self):
        return {
            "name": self.name,
            "portions": self.portions,
            "ingredients": self.ingredients,
            "instructions": self.instructions
        }

class RecipeManager:
    def __init__(self):
        self.recipes = []

    def add_recipe(self, recipe):
        self.recipes.append(recipe)

    def get_recipe_by_name(self, name):
        return next((r for r in self.recipes if r.name == name), None)

    def save_recipes(self, filename):
        with open(filename, 'w') as f:
            json.dump([r.to_dict() for r in self.recipes], f, indent=4)

    def load_recipes(self, filename):
        with open(filename, 'r') as f:
            data = json.load(f)
            for recipe_data in data:
                recipe = Recipe(
                    recipe_data['name'],
                    recipe_data['portions'],
                    recipe_data.get('instructions', "")
                )
                for ingredient in recipe_data['ingredients']:
                    recipe.add_ingredient(ingredient['name'], ingredient['quantity'], ingredient['unit'])
                self.add_recipe(recipe)
