class NutritionCalculator:
    def __init__(self, api_client):
        self.api_client = api_client
        self.nutrient_ids = {
            "protein": 1003,
            "calories": 1008,
            "saturated_fat": 1258,
            "monounsaturated_fat": 1292,
            "polyunsaturated_fat": 1293
        }

    def calculate_recipe_nutrition(self, recipe, portion_weight=None):
        total_nutrition = {
            "protein": 0,
            "calories": 0,
            "saturated_fat": 0,
            "unsaturated_fat": 0
        }

        for ingredient in recipe.ingredients:
            # For simplicity, we'll assume 100g of each ingredient for now.
            # A more advanced implementation would handle different units and quantities.
            search_results = self.api_client.search_food(ingredient['name'])
            if not search_results.get('foods'):
                print(f"Warning: Could not find nutritional information for {ingredient['name']}")
                continue

            # Get the first food item from the search results
            food = search_results['foods'][0]
            fdc_id = food['fdcId']

            food_details = self.api_client.get_food_details(fdc_id)

            nutrients_in_food = {}
            for nutrient in food_details.get('foodNutrients', []):
                nutrients_in_food[nutrient['nutrient']['id']] = nutrient.get('amount', 0)

            # Calculate nutrition for the ingredient
            ingredient_nutrition = {
                "protein": nutrients_in_food.get(self.nutrient_ids["protein"], 0),
                "calories": nutrients_in_food.get(self.nutrient_ids["calories"], 0),
                "saturated_fat": nutrients_in_food.get(self.nutrient_ids["saturated_fat"], 0),
                "unsaturated_fat": (
                    nutrients_in_food.get(self.nutrient_ids["monounsaturated_fat"], 0) +
                    nutrients_in_food.get(self.nutrient_ids["polyunsaturated_fat"], 0)
                )
            }

            # Add to total nutrition, scaled by quantity
            for key, value in ingredient_nutrition.items():
                total_nutrition[key] += value * (ingredient['quantity'] / 100.0)

        if portion_weight:
            total_weight = recipe.total_weight()
            if total_weight > 0:
                ratio = portion_weight / total_weight
                for key in total_nutrition:
                    total_nutrition[key] *= ratio

        return total_nutrition
