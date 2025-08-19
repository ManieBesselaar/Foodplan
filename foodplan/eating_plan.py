import json
from foodplan.recipe import Recipe

class EatingPlan:
    def __init__(self, name):
        self.name = name
        self.daily_meals = {
            "Monday": [],
            "Tuesday": [],
            "Wednesday": [],
            "Thursday": [],
            "Friday": [],
            "Saturday": [],
            "Sunday": []
        }

    def add_meal(self, day, recipe):
        if day in self.daily_meals:
            self.daily_meals[day].append(recipe)

    def to_dict(self):
        return {
            "name": self.name,
            "daily_meals": {day: [r.to_dict() for r in recipes] for day, recipes in self.daily_meals.items()}
        }

class EatingPlanManager:
    def __init__(self, recipe_manager):
        self.eating_plans = []
        self.recipe_manager = recipe_manager

    def add_plan(self, plan):
        self.eating_plans.append(plan)

    def save_plans(self, filename):
        with open(filename, 'w') as f:
            json.dump([p.to_dict() for p in self.eating_plans], f, indent=4)

    def load_plans(self, filename):
        with open(filename, 'r') as f:
            data = json.load(f)
            for plan_data in data:
                plan = EatingPlan(plan_data['name'])
                for day, recipes_data in plan_data['daily_meals'].items():
                    for recipe_data in recipes_data:
                        recipe = self.recipe_manager.get_recipe_by_name(recipe_data['name'])
                        if recipe:
                            plan.add_meal(day, recipe)
                self.add_plan(plan)
