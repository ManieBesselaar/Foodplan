import requests
from foodplan.cache import CacheManager

class FoodDataAPI:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.nal.usda.gov/fdc/v1"
        self.cache = CacheManager()

    def search_food(self, query):
        """Searches for a food by query, using a cache."""
        cached_response = self.cache.get(query)
        if cached_response:
            return cached_response

        params = {
            "query": query,
            "api_key": self.api_key
        }
        response = requests.get(f"{self.base_url}/foods/search", params=params)
        response.raise_for_status()  # Raise an exception for bad status codes

        data = response.json()
        self.cache.set(query, data)
        return data

    def get_food_details(self, fdc_id):
        """Gets the details of a specific food by its FDC ID."""
        params = {
            "api_key": self.api_key
        }
        response = requests.get(f"{self.base_url}/food/{fdc_id}", params=params)
        response.raise_for_status()
        return response.json()
