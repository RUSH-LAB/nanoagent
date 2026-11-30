"""read_recipes: the recipes asked for."""

from .checks import names_input, recipe_problem, result


def verify_input(value):
    return names_input(value.recipes, "recipes")


def verify_output(input_value, output_value, workspace):
    if [recipe.name for recipe in output_value.recipes] != input_value.recipes:
        return result(False, "the recipes are not the ones asked for, in order")
    for recipe in output_value.recipes:
        problem = recipe_problem(recipe)
        if problem:
            return result(False, problem)
    return result(True, "the recipes are read", recipes=len(output_value.recipes))
