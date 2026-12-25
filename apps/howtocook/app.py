"""HowToCook, the open Chinese cookbook, through the tools of worryzyy/HowToCook-mcp.

The five tools have the names and arguments of https://github.com/worryzyy/HowToCook-mcp at d702e228 (version 0.2.2). It
has no licence file, so nothing is copied from it: every description in connector.json is ours, in English and Chinese.
The recipes are those of https://github.com/Anduin2017/HowToCook, which is in the public domain (Unlicense). Read-only.

What the tools do is what the connector does: a list has each recipe's name and description, or also its ingredients; a
recipe is found by its id, its name or a part of its name; ``recommendMeals`` leaves out the recipes that hold a text to
avoid, picks at random and never the same recipe twice, and adds up the ingredients; ``whatToEat`` follows HowToCook's own rule (tips/如何选择现在吃什么.md at 060a7433): one dish more than there are
people, as many of meat as without or one more, with a fish for more than 8 people and meat of different animals.

Different here, and so ours:

  * the random picks are drawn from the run's date and the number of the call, so that a run can be repeated;
  * what no id or name fits is searched for by words in the names, categories, descriptions and ingredients, best first, 番茄
    and 西红柿 as one word; of words that are not Chinese all must fit. The connector looks for the whole text in names and
    descriptions. Both show 5, and here the answer tells how many fit;
  * a name that two recipes have shows both, where the connector takes the first;
  * ``recipeCount`` is the number of recipes; the connector counts an ingredient a recipe lists twice as two;
  * a plan or menu with fewer dishes than it should have, since the recipes ran out, says so in ``note``;
  * which part of the shopping plan an ingredient goes in is decided by our own words (AISLES);
  * a text to avoid is looked for in all a recipe says: its name, category, description, ingredients, steps, notes and tags.
    The connector looks only in the names of the ingredients, and so serves 温泉蛋, whose list is empty, to who cannot eat 鸡蛋.
    A dish that only compares the size of something with an egg is left out too. A text that no recipe has is refused, since it
    would leave out nothing: 花生过敏 or peanut, say. ``leftOut`` tells how many recipes each text left out, and an empty text
    counts as not given;
  * the shopping list shows beside each recipe the amount that it writes; the connector gives only totals.

The data is ``recipes``, each in the form of the connector's all_recipes.json: ``id``, ``name``, ``description``, ``category``,
``difficulty`` (1 to 5), ``servings``, ``ingredients`` (``name``, ``text_quantity`` as the recipe writes it, ``quantity`` and
``unit`` or null, ``notes``) and ``steps``; maybe the times in minutes, ``tags``, ``additional_notes`` and where it is from.
In that file ``quantity`` is always null, the amounts being only in ``text_quantity``; ``servings`` is not reliable, being always 1
even where the text names another number of people; and some ingredients are tools, such as 铁锅. A case that turns on one of these must correct it first.
"""

import json
import random
import re
from decimal import Decimal
from typing import Any

from apps import App, ToolError, hits, problem, terms

CATEGORIES = ("素菜", "荤菜", "水产", "早餐", "主食", "半成品加工", "汤", "饮品", "调料", "甜品")
WEEKDAYS, WEEKEND = ("周一", "周二", "周三", "周四", "周五"), ("周六", "周日")
LUNCH = ("主食", "水产", "荤菜", "素菜", "甜品")
MEATS = ("猪肉", "鸡肉", "牛肉", "羊肉", "鸭肉", "鱼肉")
MOST_FOUND = 5
# The parts of the shopping plan and words in the names of what goes there. The first that fits decides.
AISLES = {
    "spices": ("盐", "糖", "酱", "醋", "料酒", "生抽", "老抽", "蚝油", "香油", "麻油", "籽油", "味精", "鸡精", "胡椒", "花椒", "八角", "桂皮", "香叶", "孜然", "淀粉"),
    "fresh": ("肉", "鱼", "虾", "蟹", "蛋", "奶", "菜", "豆腐", "豆芽", "瓜", "茄", "菇", "椒", "葱", "姜", "蒜", "土豆", "萝卜", "玉米", "果", "柠檬", "排骨", "鸡", "鸭", "牛", "笋", "木耳"),
    "pantry": ("米", "面", "油", "罐头", "燕麦", "粉", "酵母", "豆", "干"),
}

TEXT, SOME, WHOLE = {"type": "string"}, {"type": "string", "pattern": r"\S"}, {"type": "integer", "minimum": 1, "maximum": 100_000}
MINUTES, MAYBE = {"type": ["integer", "null"], "minimum": 0, "maximum": 1_000_000}, {"type": ["string", "null"]}


def of(items: dict[str, Any], **limits: int) -> dict[str, Any]:
    return {"type": "array", "items": items, **limits}


def shape(required: dict[str, Any], optional: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"type": "object", "properties": required | (optional or {}), "required": list(required), "additionalProperties": False}


INGREDIENT = shape({"name": SOME, "text_quantity": TEXT}, {"quantity": {"type": ["number", "null"], "exclusiveMinimum": 0, "maximum": 1_000_000}, "unit": MAYBE, "notes": TEXT})
RECIPE = shape(
    {
        **{"id": SOME, "name": SOME, "description": TEXT, "category": {"type": "string", "enum": list(CATEGORIES)}, "difficulty": {"type": "integer", "minimum": 1, "maximum": 5}},
        **{"servings": WHOLE, "ingredients": of(INGREDIENT), "steps": of(shape({"step": WHOLE, "description": SOME}))},
    },
    {
        **{"source_path": TEXT, "image_path": MAYBE, "images": of(TEXT), "tags": of(TEXT), "additional_notes": of(TEXT)},
        **{"prep_time_minutes": MINUTES, "cook_time_minutes": MINUTES, "total_time_minutes": MINUTES},
    },
)
STATE = shape({"recipes": of(RECIPE, minItems=1)})


def answer(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)


def simple(recipe: dict[str, Any]) -> dict[str, Any]:
    return {**{key: recipe[key] for key in ("id", "name", "description")}, "ingredients": [{key: item[key] for key in ("name", "text_quantity")} for item in recipe["ingredients"]]}


def bare(text: str) -> str:
    """A name or a query as they are compared: without 的做法 (how to make), and with one word for tomato."""
    return re.sub("的?做法", "", text.casefold()).strip().replace("番茄", "西红柿")


def has_ingredient(recipe: dict[str, Any], text: str) -> bool:
    return any(text in item["name"] for item in recipe["ingredients"])


def says(recipe: dict[str, Any], text: str) -> bool:
    """Whether anything the recipe says has ``text``."""
    ingredients = [item.get(key, "") for item in recipe["ingredients"] for key in ("name", "text_quantity", "notes")]
    said = [*(recipe[key] for key in ("name", "category", "description")), *ingredients, *(step["description"] for step in recipe["steps"]), *recipe.get("additional_notes", []), *recipe.get("tags", [])]
    return any(text.casefold() in one.casefold() for one in said)


def short_of(wanted: int, found: int) -> dict[str, str]:
    """What an answer says when it has fewer dishes than it should."""
    return {"note": f"菜谱不够：应有 {wanted} 道菜，只选出 {found} 道。Not enough recipes: {found} of {wanted} dishes could be filled."} if found < wanted else {}


def groceries(recipes: list[dict[str, Any]]) -> dict[str, Any]:
    """All the recipes need, by ingredient, the most used first. An amount is added up only when every recipe gives one, in
    the same unit; the recipes' amounts are not scaled to the number of people."""
    needed: dict[str, dict[str, Any]] = {}
    for recipe in recipes:
        for item in recipe["ingredients"]:
            entry = needed.setdefault(item["name"].casefold(), {"name": item["name"], "amounts": [], "used": {}})
            entry["amounts"].append((item.get("quantity"), item.get("unit")))
            entry["used"].setdefault(recipe["id"], {"name": recipe["name"], "text_quantity": []})["text_quantity"].append(item["text_quantity"])
    ingredients, plan = [], {"fresh": [], "pantry": [], "spices": [], "others": []}
    for entry in sorted(needed.values(), key=lambda entry: -len(entry["used"])):
        units = {unit for _, unit in entry["amounts"]}
        known = len(units) == 1 and None not in units | {amount for amount, _ in entry["amounts"]} or len(entry["amounts"]) == 1
        amounts = [Decimal(str(amount)) for amount, _ in entry["amounts"] if amount is not None]
        total = sum(amounts) if known and amounts else None
        ingredients.append({
            **{"name": entry["name"], "totalQuantity": total if total is None else int(total) if total == int(total) else float(total), "unit": units.pop() if known else None},
            **{"recipeCount": len(entry["used"]), "recipes": list(entry["used"].values())},
        })
        plan[next((aisle for aisle, words in AISLES.items() if any(word in entry["name"] for word in words)), "others")].append(entry["name"])
    return {"ingredients": ingredients, "shoppingPlan": plan}


class HowToCook(App):
    def check_state(self) -> None:
        if wrong := problem(STATE, self.state, "the data", {}):
            raise ValueError(wrong)
        self.recipes = {recipe["id"]: recipe for recipe in self.state["recipes"]}
        if len(self.recipes) != len(self.state["recipes"]):
            raise ValueError("recipes: two have the same id")
        for recipe in self.state["recipes"]:
            if [step["step"] for step in recipe["steps"]] != list(range(1, len(recipe["steps"]) + 1)):
                raise ValueError(f"recipe {recipe['id']}: its steps must be numbered 1, 2, ...")
            prepare, cook, total = (recipe.get(f"{name}_time_minutes") for name in ("prep", "cook", "total"))
            if total is not None and total < max(prepare or 0, cook or 0):
                raise ValueError(f"recipe {recipe['id']}: its total time is less than its preparation or cooking time")

    def normalize_arguments(self, tool: dict[str, Any], arguments: dict[str, Any]) -> dict[str, Any]:
        needed = tool["inputSchema"].get("required", [])
        return {key: value for key, value in arguments.items() if key in needed or value is not None}

    def chance(self) -> random.Random:
        return random.Random(f"{self.today}/{self.new_number()}")

    def mcp_howtocook_getAllRecipes(self, no_param: str = "") -> str:
        return answer([{"name": recipe["name"], "description": recipe["description"]} for recipe in self.state["recipes"]])

    def mcp_howtocook_getRecipesByCategory(self, category: str) -> str:
        return answer([simple(recipe) for recipe in self.state["recipes"] if recipe["category"] == category])

    def mcp_howtocook_getRecipeById(self, query: str) -> str:
        if not terms(bare(asked := query.strip())):
            raise ToolError(f"query must be the name or id of a recipe, or words in it, not {json.dumps(query, ensure_ascii=False)}")
        recipes, plain = self.state["recipes"], bare(asked)
        same = [recipe for recipe in recipes if bare(recipe["name"]) == plain]
        found = [self.recipes[asked]] if asked in self.recipes else same or [recipe for recipe in recipes if plain in bare(recipe["name"])]
        if len(found) == 1:
            return answer(found[0])
        if not same:
            ranked, least = [], 1 if re.search("[\u4e00-\u9fff]", plain) else len(terms(plain))
            for recipe in recipes:
                name = bare(recipe["name"])
                texts = (name, recipe["category"], *(bare(text) for text in (recipe["description"], "，".join(item["name"] for item in recipe["ingredients"]))))
                if (every := hits(plain, *texts)) >= least:
                    ranked.append(((every, plain in name, hits(plain, name), -len(name)), recipe))
            found = [recipe for _, recipe in sorted(ranked, key=lambda row: row[0], reverse=True)]
        if not found:
            raise ToolError(answer({"error": "没有找到菜谱，请用中文菜名或食材。No recipe fits. The recipes are in Chinese: give a dish or an ingredient in Chinese, such as 西红柿.", "query": query}), flagged=False)
        return answer({
            "message": f"没有唯一匹配，共 {len(found)} 个可能的菜谱，最相关的在前。No single match: the best {min(len(found), MOST_FOUND)} of {len(found)}, best first.",
            "query": query,
            "possibleMatches": [{key: recipe[key] for key in ("id", "name", "description", "category")} for recipe in found[:MOST_FOUND]],
        })

    def mcp_howtocook_recommendMeals(self, peopleCount: int, allergies: list[str] | None = None, avoidItems: list[str] | None = None) -> str:
        avoided = dict.fromkeys(text.strip() for text in [*(allergies or []), *(avoidItems or [])] if text.strip())
        said = {text: {recipe["id"] for recipe in self.state["recipes"] if says(recipe, text)} for text in avoided}
        if unknown := [text for text, recipes in said.items() if not recipes]:
            raise ToolError(f"没有菜谱提到：{'、'.join(unknown)}。No plan was made: no recipe mentions this, so nothing would be left out. Give each food by itself, in Chinese as recipes write it, such as 花生 or 虾, and leave out a food that no recipe uses")
        without = set().union(*said.values())
        left: dict[str, list[dict[str, Any]]] = {category: [] for category in CATEGORIES}
        for recipe in self.state["recipes"]:
            if recipe["id"] not in without:
                left[recipe["category"]].append(recipe)
        chance, chosen, wanted = self.chance(), [], 0

        def pick(count: int, among: tuple[str, ...]) -> list[dict[str, Any]]:
            """``count`` dishes, each of a random category of those that have recipes left."""
            nonlocal wanted
            wanted, dishes = wanted + count, []
            for _ in range(count):
                if categories := [category for category in among if left[category]]:
                    recipes = left[chance.choice(categories)]
                    dishes.append(recipes.pop(chance.randrange(len(recipes))))
            chosen.extend(dishes)
            return [simple(dish) for dish in dishes]

        def pick_weekend(count: int) -> list[dict[str, Any]]:
            """Meat and fish in turn, or a staple when there is no more of one."""
            turns = [("荤菜", "水产")[number % 2] for number in range(count)]
            return [dish for category in turns for dish in pick(1, (category if left[category] else "主食",))]

        # People / 5 and / 3, rounded up, as the connector counts.
        few, more = -(-peopleCount // 5), max(2, -(-peopleCount // 3))
        weekdays = [{"day": day, "breakfast": pick(few, ("早餐",)), "lunch": pick(more, LUNCH), "dinner": pick(more, (*LUNCH, "汤"))} for day in WEEKDAYS]
        plenty = more + (1 if peopleCount <= 4 else 2)
        weekend = [{"day": day, "breakfast": pick(more, ("早餐",)), "lunch": pick_weekend(plenty), "dinner": pick_weekend(plenty)} for day in WEEKEND]
        return answer({"weekdays": weekdays, "weekend": weekend, "groceryList": groceries(chosen), **({"leftOut": {text: len(recipes) for text, recipes in said.items()}} if said else {}), **short_of(wanted, len(chosen))})

    def mcp_howtocook_whatToEat(self, peopleCount: int) -> str:
        chance, dishes = self.chance(), []
        meat = [recipe for recipe in self.state["recipes"] if recipe["category"] in ("荤菜", "水产")]
        plain = [recipe for recipe in self.state["recipes"] if recipe["category"] in ("素菜", "汤", "甜品")]
        meat_count, plain_count = (peopleCount + 2) // 2, (peopleCount + 1) // 2

        def take(recipes: list[dict[str, Any]], among: list[dict[str, Any]]) -> None:
            dishes.append(chance.choice(among))
            recipes.remove(dishes[-1])

        if peopleCount > 8 and (fish := [recipe for recipe in meat if recipe["category"] == "水产"]):
            take(meat, fish)
        for animal in chance.sample(MEATS, len(MEATS)):
            if len(dishes) < meat_count and (among := [recipe for recipe in meat if has_ingredient(recipe, animal)]):
                take(meat, among)
        while len(dishes) < meat_count and meat:
            take(meat, meat)
        meats = len(dishes)
        while len(dishes) < meats + plain_count and plain:
            take(plain, plain)
        return answer({
            **{"peopleCount": peopleCount, "meatDishCount": meats, "vegetableDishCount": len(dishes) - meats, "dishes": [simple(dish) for dish in dishes]},
            **{"message": f"为 {peopleCount} 人推荐：{meats} 道荤菜，{len(dishes) - meats} 道素菜。", **short_of(meat_count + plain_count, len(dishes))},
        })
