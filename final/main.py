import random


class Recipe:
    def __init__(self, name, ingredients, time, difficulty):
        if name.strip() == "":
            raise ValueError("Name cannot be empty.")

        if len(ingredients) == 0:
            raise ValueError("Ingredients cannot be empty.")

        if time <= 0:
            raise ValueError("Time must be greater than 0.")

        self.name = name.strip()
        self.ingredients = ingredients
        self.time = time
        self.difficulty = difficulty.strip()

    def display(self):
        print()
        print("Recipe name:", self.name)
        print("Ingredients:", ", ".join(self.ingredients))
        print("Time:", self.time, "minutes")
        print("Difficulty:", self.difficulty)

    def to_file_format(self):
        foods = ",".join(self.ingredients)
        return f"{self.name}|{foods}|{self.time}|{self.difficulty}"


class RecipeBook:
    def __init__(self, recipe_filename, favorite_filename):
        self.recipe_filename = recipe_filename
        self.favorite_filename = favorite_filename
        self.recipes = []
        self.favorites = []

    def load_recipes(self):
        try:
            with open(self.recipe_filename, "r") as f:
                for line in f:
                    line = line.strip()

                    if line == "":
                        continue

                    data = line.split("|")

                    if len(data) != 4:
                        continue

                    try:
                        recipe_name = data[0]

                        food_list = [
                            food.strip().lower()
                            for food in data[1].split(",")
                            if food.strip() != ""
                        ]

                        cook_time = int(data[2])
                        level = data[3]

                        one_recipe = Recipe(recipe_name, food_list, cook_time, level)
                        self.recipes.append(one_recipe)

                    except ValueError:
                        continue

            print("Loaded", len(self.recipes), "recipes.")

        except FileNotFoundError:
            print("Recipe file was not found.")

    def load_favorites(self):
        try:
            with open(self.favorite_filename, "r") as f:
                for line in f:
                    name = line.strip()

                    if name == "":
                        continue

                    self.favorites.append(name)

            print("Loaded", len(self.favorites), "favorite recipes.")

        except FileNotFoundError:
            print("Favorite file was not found.")

    def save_recipes(self):
        with open(self.recipe_filename, "w") as f:
            for one_recipe in self.recipes:
                f.write(one_recipe.to_file_format() + "\n")

        print("Recipes saved.")

    def save_favorites(self):
        with open(self.favorite_filename, "w") as f:
            for name in self.favorites:
                f.write(name + "\n")

        print("Favorites saved.")

    def save_all(self):
        self.save_recipes()
        self.save_favorites()

    def view_all_recipes(self):
        if len(self.recipes) == 0:
            print("There are no recipes.")
            return

        print()
        print("All recipes:")

        for one_recipe in self.recipes:
            one_recipe.display()

    def add_recipe(self):
        try:
            recipe_name = input("Recipe name: ").strip()

            food_text = input("Ingredients, separated by commas: ").strip()

            food_list = [
                food.strip().lower()
                for food in food_text.split(",")
                if food.strip() != ""
            ]

            cook_time = int(input("Cooking time in minutes: "))

            level = input("Difficulty, Easy/Medium/Hard: ").strip()

            new_recipe = Recipe(recipe_name, food_list, cook_time, level)
            self.recipes.append(new_recipe)

            print("New recipe added.")

        except ValueError as error:
            print("Input error:", error)

    def find_recipe_by_name(self, recipe_name):
        for one_recipe in self.recipes:
            if one_recipe.name.lower() == recipe_name.lower():
                return one_recipe

        return None

    def basic_search_by_ingredients(self):
        food_text = input("Enter the ingredients you have: ").strip()

        if food_text == "":
            print("No ingredients entered.")
            return

        have_list = [
            food.strip().lower()
            for food in food_text.split(",")
            if food.strip() != ""
        ]

        print()
        print("Recipes you can cook:")

        found = False

        for one_recipe in self.recipes:
            missing_list = []

            for food in one_recipe.ingredients:
                if food not in have_list:
                    missing_list.append(food)

            if len(missing_list) == 0:
                print()
                print("You can cook:", one_recipe.name)
                one_recipe.display()
                found = True

        if found == False:
            print("No full match found.")

    def calculate_match_score(self, one_recipe, have_list, expire_list):
        match_count = 0
        bonus = 0
        missing_list = []

        for food in one_recipe.ingredients:
            if food in have_list:
                match_count = match_count + 1

                if food in expire_list:
                    bonus = bonus + 10
            else:
                missing_list.append(food)

        score = match_count / len(one_recipe.ingredients) * 100
        score = score + bonus

        if score > 100:
            score = 100

        return score, missing_list

    def smart_recommendation(self):
        if len(self.recipes) == 0:
            print("There are no recipes.")
            return

        food_text = input("Enter the ingredients you have: ").strip()

        if food_text == "":
            print("You need to enter at least one ingredient.")
            return

        expire_text = input("Enter ingredients that will expire soon: ").strip()

        try:
            max_time = int(input("Maximum cooking time: "))

            if max_time <= 0:
                raise ValueError("Time must be greater than 0.")

        except ValueError as error:
            print("Input error:", error)
            return

        have_list = [
            food.strip().lower()
            for food in food_text.split(",")
            if food.strip() != ""
        ]

        expire_list = [
            food.strip().lower()
            for food in expire_text.split(",")
            if food.strip() != ""
        ]

        result_list = []

        for one_recipe in self.recipes:
            if one_recipe.time > max_time:
                continue

            score, missing_list = self.calculate_match_score(
                one_recipe,
                have_list,
                expire_list
            )

            result_list.append({
                "recipe": one_recipe,
                "score": score,
                "missing": missing_list
            })

        if len(result_list) == 0:
            print("No recipe found under this time.")
            return

        result_list.sort(key=lambda item: (-item["score"], len(item["missing"])))

        print()
        print("Smart recommendation results:")

        for item in result_list:
            one_recipe = item["recipe"]
            score = item["score"]
            missing_list = item["missing"]

            print()
            print("Recipe:", one_recipe.name)
            print("Match score:", round(score, 1), "%")
            print("Missing ingredient number:", len(missing_list))
            print("Cooking time:", one_recipe.time, "minutes")
            print("Difficulty:", one_recipe.difficulty)

            if len(missing_list) == 0:
                print("You have all ingredients.")
            else:
                print("Missing ingredients:", ", ".join(missing_list))

            used_expire_list = []

            for food in one_recipe.ingredients:
                if food in expire_list:
                    used_expire_list.append(food)

            if len(used_expire_list) > 0:
                print("Uses expiring ingredients:", ", ".join(used_expire_list))

    def add_to_favorites(self):
        recipe_name = input("Enter recipe name to add to favorites: ").strip()

        if recipe_name == "":
            print("Recipe name cannot be empty.")
            return

        one_recipe = self.find_recipe_by_name(recipe_name)

        if one_recipe is None:
            print("Recipe not found.")
            return

        for name in self.favorites:
            if name.lower() == one_recipe.name.lower():
                print("This recipe is already in favorites.")
                return

        self.favorites.append(one_recipe.name)
        print(one_recipe.name, "was added to favorites.")

    def view_favorites(self):
        if len(self.favorites) == 0:
            print("There are no favorite recipes.")
            return

        print()
        print("Favorite recipes:")

        for recipe_name in self.favorites:
            one_recipe = self.find_recipe_by_name(recipe_name)

            if one_recipe is None:
                continue

            one_recipe.display()

    def remove_from_favorites(self):
        if len(self.favorites) == 0:
            print("There are no favorite recipes.")
            return

        recipe_name = input("Enter recipe name to remove: ").strip()

        if recipe_name == "":
            print("Recipe name cannot be empty.")
            return

        found_name = None

        for name in self.favorites:
            if name.lower() == recipe_name.lower():
                found_name = name
                break

        if found_name is None:
            print("This recipe is not in favorites.")
            return

        self.favorites.remove(found_name)
        print(found_name, "was removed from favorites.")

    def random_recipe(self):
        if len(self.recipes) == 0:
            print("There are no recipes.")
            return

        one_recipe = random.choice(self.recipes)

        print()
        print("Random recipe:")
        one_recipe.display()


def show_menu():
    print()
    print("==== Smart Recipe Rescue ====")
    print("1. View all recipes")
    print("2. Search recipes by ingredients")
    print("3. Smart recommendation")
    print("4. Add new recipe")
    print("5. Add recipe to favorites")
    print("6. View favorite recipes")
    print("7. Remove recipe from favorites")
    print("8. Random recipe")
    print("9. Save")
    print("10. Save and exit")


def main():
    book = RecipeBook("recipes.txt", "favorites.txt")
    book.load_recipes()
    book.load_favorites()

    while True:
        show_menu()
        choice = input("Choose: ").strip()

        if choice == "1":
            book.view_all_recipes()

        elif choice == "2":
            book.basic_search_by_ingredients()

        elif choice == "3":
            book.smart_recommendation()

        elif choice == "4":
            book.add_recipe()

        elif choice == "5":
            book.add_to_favorites()

        elif choice == "6":
            book.view_favorites()

        elif choice == "7":
            book.remove_from_favorites()

        elif choice == "8":
            book.random_recipe()

        elif choice == "9":
            book.save_all()

        elif choice == "10":
            book.save_all()
            print("Program ended.")
            break

        else:
            print("Please enter a number from 1 to 10.")
            continue


if __name__ == "__main__":
    main()