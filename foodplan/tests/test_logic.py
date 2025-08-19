import pytest
from foodplan.recipe import Recipe, RecipeManager
from foodplan.eating_plan import EatingPlan, EatingPlanManager
from foodplan.nutrition import NutritionCalculator
from foodplan.shopping_list import ShoppingList
import os

@pytest.fixture
def recipe():
    return Recipe("Test Recipe", 2, "Test Instructions")

@pytest.fixture
def recipe_manager():
    return RecipeManager()

@pytest.fixture
def eating_plan_manager(recipe_manager):
    return EatingPlanManager(recipe_manager)

def test_create_recipe(recipe):
    assert recipe.name == "Test Recipe"
    assert recipe.portions == 2
    assert recipe.instructions == "Test Instructions"
    assert recipe.ingredients == []

def test_add_ingredient(recipe):
    recipe.add_ingredient("Test Ingredient", 100, "g")
    assert len(recipe.ingredients) == 1
    assert recipe.ingredients[0]["name"] == "Test Ingredient"
    assert recipe.ingredients[0]["quantity"] == 100
    assert recipe.ingredients[0]["unit"] == "g"

def test_recipe_manager_save_load(recipe_manager, recipe, tmpdir):
    recipe.add_ingredient("Test Ingredient", 100, "g")
    recipe_manager.add_recipe(recipe)

    test_file = os.path.join(tmpdir, "recipes.json")
    recipe_manager.save_recipes(test_file)

    new_recipe_manager = RecipeManager()
    new_recipe_manager.load_recipes(test_file)

    assert len(new_recipe_manager.recipes) == 1
    loaded_recipe = new_recipe_manager.recipes[0]
    assert loaded_recipe.name == "Test Recipe"
    assert len(loaded_recipe.ingredients) == 1
    assert loaded_recipe.ingredients[0]["name"] == "Test Ingredient"

def test_eating_plan_manager_save_load(eating_plan_manager, recipe_manager, recipe, tmpdir):
    recipe.add_ingredient("Test Ingredient", 100, "g")
    recipe_manager.add_recipe(recipe)

    plan = EatingPlan("Test Plan")
    plan.add_meal("Monday", recipe)
    eating_plan_manager.add_plan(plan)

    test_file = os.path.join(tmpdir, "plans.json")
    eating_plan_manager.save_plans(test_file)

    new_eating_plan_manager = EatingPlanManager(recipe_manager)
    new_eating_plan_manager.load_plans(test_file)

    assert len(new_eating_plan_manager.eating_plans) == 1
    loaded_plan = new_eating_plan_manager.eating_plans[0]
    assert loaded_plan.name == "Test Plan"
    assert len(loaded_plan.daily_meals["Monday"]) == 1
    assert loaded_plan.daily_meals["Monday"][0].name == "Test Recipe"

def test_nutrition_calculator(mocker):
    mock_api_client = mocker.Mock()
    mock_api_client.search_food.return_value = {
        "foods": [{"fdcId": 123}]
    }
    mock_api_client.get_food_details.return_value = {
        "foodNutrients": [
            {"nutrient": {"id": 1003}, "amount": 10}, # Protein
            {"nutrient": {"id": 1008}, "amount": 200}, # Calories
            {"nutrient": {"id": 1258}, "amount": 5},  # Saturated Fat
            {"nutrient": {"id": 1292}, "amount": 8},  # Monounsaturated Fat
            {"nutrient": {"id": 1293}, "amount": 2},  # Polyunsaturated Fat
        ]
    }

    calculator = NutritionCalculator(mock_api_client)
    recipe = Recipe("Test Recipe", 1)
    recipe.add_ingredient("Test Food", 100, "g")

    nutrition = calculator.calculate_recipe_nutrition(recipe)

    assert nutrition["protein"] == 10
    assert nutrition["calories"] == 200
    assert nutrition["saturated_fat"] == 5
    assert nutrition["unsaturated_fat"] == 10

def test_shopping_list():
    recipe1 = Recipe("Recipe 1", 1)
    recipe1.add_ingredient("Ingredient A", 100, "g")
    recipe1.add_ingredient("Ingredient B", 200, "g")

    recipe2 = Recipe("Recipe 2", 1)
    recipe2.add_ingredient("Ingredient B", 150, "g")
    recipe2.add_ingredient("Ingredient C", 50, "g")

    shopping_list_generator = ShoppingList([recipe1, recipe2])
    shopping_list = shopping_list_generator.generate_list()

    assert shopping_list["Ingredient A"]["quantity"] == 100
    assert shopping_list["Ingredient B"]["quantity"] == 350
    assert shopping_list["Ingredient C"]["quantity"] == 50
