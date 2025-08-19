# Food Plan

A web application for managing recipes and eating plans, with nutritional information from the USDA database.

## Features

*   Create and manage eating plans for each day of the week.
*   Create and manage recipes with ingredients and cooking instructions.
*   Search for food items from the USDA database to add to your recipes.
*   Calculate nutritional information for your recipes, including calories, protein, and fats.
*   Calculate nutrition for custom portion sizes.
*   Generate a consolidated shopping list from your eating plans.

## Setup and Run

To run this application on your local machine, you will need to have Python 3 installed.

1.  **Clone the repository:**
    ```
    git clone <repository_url>
    cd <repository_directory>
    ```

2.  **Install the dependencies:**
    ```
    pip install -r foodplan/requirements.txt
    ```

3.  **Run the application:**
    ```
    python3 app.py
    ```

4.  **Access the application:**
    Open your web browser and go to `http://localhost:8080`.

## API Key

The application uses an API key to access the USDA FoodData Central API. The key is hardcoded in the `app.py` file. If you want to use your own key, you can replace the existing key in the `api_client` object instantiation.
