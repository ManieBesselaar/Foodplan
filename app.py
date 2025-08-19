from flask import Flask, render_template, request, redirect, url_for
from foodplan.eating_plan import EatingPlan, EatingPlanManager
from foodplan.recipe import Recipe, RecipeManager
from foodplan.api_client import FoodDataAPI
from foodplan.nutrition import NutritionCalculator
from foodplan.shopping_list import ShoppingList
import os

# Create a flask app
app = Flask(__name__, template_folder='foodplan/templates')

recipe_manager = RecipeManager()
plan_manager = EatingPlanManager(recipe_manager)
api_client = FoodDataAPI(api_key="rCDZ6RvsaswMRE01A4WObqQV0EeZab9JswpPuxo3")
nutrition_calculator = NutritionCalculator(api_client)
try:
    plan_manager.load_plans("eating_plans.json")
except FileNotFoundError:
    pass
try:
    recipe_manager.load_recipes("recipes.json")
except FileNotFoundError:
    pass

@app.route('/')
def index():
    return render_template('index.html', plans=plan_manager.eating_plans)

@app.route('/add_plan', methods=['POST'])
def add_plan():
    plan_name = request.form.get('plan_name')
    if plan_name:
        new_plan = EatingPlan(plan_name)
        plan_manager.add_plan(new_plan)
        plan_manager.save_plans("eating_plans.json")
    return redirect(url_for('index'))

@app.route('/plan/<plan_name>')
def view_plan(plan_name):
    plan = next((p for p in plan_manager.eating_plans if p.name == plan_name), None)
    if plan:
        return render_template('plan.html', plan=plan)
    return "Plan not found", 404

@app.route('/plan/<plan_name>/add_meal', methods=['POST'])
def add_meal(plan_name):
    plan = next((p for p in plan_manager.eating_plans if p.name == plan_name), None)
    if plan:
        day = request.form.get('day')
        recipe_name = request.form.get('recipe_name')
        if day and recipe_name:
            # If the recipe already exists, use it. Otherwise, create a new one.
            recipe = next((r for r in recipe_manager.recipes if r.name == recipe_name), None)
            if not recipe:
                recipe = Recipe(recipe_name, 1)
                recipe_manager.add_recipe(recipe)
                recipe_manager.save_recipes("recipes.json")

            plan.add_meal(day, recipe)
            plan_manager.save_plans("eating_plans.json")
        return redirect(url_for('view_plan', plan_name=plan.name))
    return "Plan not found", 404

@app.route('/recipe/<recipe_name>', methods=['GET', 'POST'])
def view_recipe(recipe_name):
    recipe = next((r for r in recipe_manager.recipes if r.name == recipe_name), None)
    if not recipe:
        return "Recipe not found", 404

    nutrition = None
    if request.method == 'POST':
        portion_weight = request.form.get('portion_weight')
        if portion_weight:
            nutrition = nutrition_calculator.calculate_recipe_nutrition(recipe, portion_weight=float(portion_weight))

    if not nutrition:
        nutrition = nutrition_calculator.calculate_recipe_nutrition(recipe)

    return render_template('recipe.html', recipe=recipe, nutrition=nutrition, search_results=None)

@app.route('/recipe/<recipe_name>/search', methods=['POST'])
def search_food(recipe_name):
    recipe = next((r for r in recipe_manager.recipes if r.name == recipe_name), None)
    if not recipe:
        return "Recipe not found", 404

    search_query = request.form.get('search_query')
    if search_query:
        search_results = api_client.search_food(search_query)
        nutrition = nutrition_calculator.calculate_recipe_nutrition(recipe)
        return render_template('recipe.html', recipe=recipe, nutrition=nutrition, search_results=search_results.get('foods', []))

    return redirect(url_for('view_recipe', recipe_name=recipe.name))

@app.route('/recipe/<recipe_name>/add_ingredient', methods=['POST'])
def add_ingredient(recipe_name):
    recipe = next((r for r in recipe_manager.recipes if r.name == recipe_name), None)
    if recipe:
        food_name = request.form.get('food_name')
        quantity = request.form.get('quantity')
        if food_name and quantity:
            recipe.add_ingredient(food_name, float(quantity), "g")
            recipe_manager.save_recipes("recipes.json")
        return redirect(url_for('view_recipe', recipe_name=recipe.name))
    return "Recipe not found", 404

@app.route('/shopping-list')
def generate_shopping_list():
    # HACK: Reload plans to get the latest recipe data
    try:
        plan_manager.load_plans("eating_plans.json")
    except FileNotFoundError:
        pass

    all_recipes = []
    for plan in plan_manager.eating_plans:
        for day in plan.daily_meals.values():
            all_recipes.extend(day)

    shopping_list_generator = ShoppingList(all_recipes)
    shopping_list = shopping_list_generator.generate_list()
    return render_template('shopping_list.html', shopping_list=shopping_list)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8080)
