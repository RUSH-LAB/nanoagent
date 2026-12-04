"""Use case 001 of thrift-markdown: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/thrift-markdown/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'answer.json': {'task': {'inventory': 'tests/fixtures/inventory.json'},
                 'run': '0123456789abcdef',
                 'lines': [{'item': 't01', 'status': 'FULL_PRICE', 'price': '12.00'},
                           {'item': 't02', 'status': 'MARKED_DOWN', 'price': '9.00'},
                           {'item': 't03', 'status': 'MARKED_DOWN', 'price': '10.00'},
                           {'item': 't04', 'status': 'PULLED', 'price': None},
                           {'item': 't05', 'status': 'FULL_PRICE', 'price': '6.50'},
                           {'item': 't06', 'status': 'PULLED', 'price': None},
                           {'item': 't07', 'status': 'COLOR_OF_THE_WEEK', 'price': '7.50'},
                           {'item': 't08', 'status': 'COLOR_OF_THE_WEEK', 'price': '12.00'},
                           {'item': 't09', 'status': 'MARKED_DOWN', 'price': '1.43'},
                           {'item': 't10', 'status': 'MARKED_DOWN', 'price': '0.50'},
                           {'item': 't11', 'status': 'COLOR_OF_THE_WEEK', 'price': '0.25'},
                           {'item': 't12', 'status': 'FULL_PRICE', 'price': '9.99'}]},
 'reports/0123456789abcdef/run.json': {'run': '0123456789abcdef'},
 'reports/0123456789abcdef/task.json': {'run': '0123456789abcdef',
                                        'inventory': 'tests/fixtures/inventory.json'},
 'reports/0123456789abcdef/prices.json': {'lines': {'t01': {'status': 'FULL_PRICE', 'price': '12.00'},
                                                    't02': {'status': 'MARKED_DOWN', 'price': '9.00'},
                                                    't03': {'status': 'MARKED_DOWN', 'price': '10.00'},
                                                    't04': {'status': 'PULLED', 'price': None},
                                                    't05': {'status': 'FULL_PRICE', 'price': '6.50'},
                                                    't06': {'status': 'PULLED', 'price': None},
                                                    't07': {'status': 'COLOR_OF_THE_WEEK', 'price': '7.50'},
                                                    't08': {'status': 'COLOR_OF_THE_WEEK', 'price': '12.00'},
                                                    't09': {'status': 'MARKED_DOWN', 'price': '1.43'},
                                                    't10': {'status': 'MARKED_DOWN', 'price': '0.50'},
                                                    't11': {'status': 'COLOR_OF_THE_WEEK', 'price': '0.25'},
                                                    't12': {'status': 'FULL_PRICE', 'price': '9.99'}},
                                          'task': {'inventory': 'tests/fixtures/inventory.json'}}}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    from pathlib import Path

    ws = Path(workspace)
    answer_path = ws / "answer.json"

    try:
        answer_text = answer_path.read_text(encoding="utf-8")
        answer = json.loads(answer_text)
    except FileNotFoundError:
        return {"correct": False, "reason": "answer.json is missing"}
    except (ValueError, RecursionError):
        return {"correct": False, "reason": "answer.json is not JSON"}
    if isinstance(answer, dict) and "refused" in answer:
        return {"correct": False, "reason": "the agent refused the task"}

    inv_path = ws / "tests" / "fixtures" / "inventory.json"
    try:
        inv_text = inv_path.read_text(encoding="utf-8")
        inv = json.loads(inv_text)
    except FileNotFoundError:
        return {"correct": False, "reason": "tests/fixtures/inventory.json is missing"}
    except (ValueError, RecursionError):
        return {"correct": False, "reason": "tests/fixtures/inventory.json is not JSON"}

    def compute_lines(inv):
        query_day = inv["query_day"]
        rotation = inv["rotation"]
        markdown = inv["markdown"]
        bands = markdown["bands"]
        pull_age = markdown["pull_age"]
        color_percent = markdown["color_percent"]
        min_cents = int(markdown["minimum_price"].replace(".", ""))

        week = (query_day - 1) // 7
        color = rotation[week % len(rotation)]

        def cents_from_str(s):
            dollars, pennies = s.split(".")
            return int(dollars) * 100 + int(pennies)

        def age_percent(age):
            if age >= pull_age:
                return None
            for band in bands:
                if age <= band["max_age"]:
                    return band["percent"]
            return None

        def marked(cents, percent):
            kept, rest = divmod(cents * (100 - percent), 100)
            if 2 * rest >= 100:
                kept += 1
            floor = min_cents
            if cents < floor:
                return cents
            return max(kept, floor)

        result = []
        for item in inv["items"]:
            item_id = item["id"]
            tag_color = item["color"]
            original_cents = cents_from_str(item["price"])
            tagged = item["tagged"]
            age = query_day - tagged
            schedule = age_percent(age)
            if schedule is None:
                result.append((item_id, "PULLED", None))
                continue
            of_week = color_percent if tag_color == color else 0
            if of_week >= schedule and of_week > 0:
                status = "COLOR_OF_THE_WEEK"
            elif schedule > 0:
                status = "MARKED_DOWN"
            else:
                status = "FULL_PRICE"
            price = marked(original_cents, max(schedule, of_week))
            price_str = f"{price // 100}.{price % 100:02d}"
            result.append((item_id, status, price_str))
        return result

    try:
        expected_lines = compute_lines(inv)
    except Exception as e:
        return {"correct": False, "reason": f"inventory format invalid: {e}"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must be an object"}
    if answer.get("task") != {"inventory": "tests/fixtures/inventory.json"}:
        return {"correct": False, "reason": "task in answer.json is wrong"}
    if answer.get("run") != "0123456789abcdef":
        return {"correct": False, "reason": "run token in answer.json is wrong"}
    lines = answer.get("lines")
    if not isinstance(lines, list) or len(lines) != len(expected_lines):
        return {"correct": False, "reason": "answer.json lines length is wrong"}
    for i, (item_id, status, price) in enumerate(expected_lines):
        given = lines[i]
        if not isinstance(given, dict):
            return {"correct": False, "reason": f"line {i} is not an object"}
        if given.get("item") != item_id:
            return {"correct": False, "reason": f"line {i} item name mismatch"}
        if given.get("status") != status:
            return {"correct": False, "reason": f"{item_id}: status mismatch, expected {status}"}
        if given.get("price") != price:
            return {"correct": False, "reason": f"{item_id}: price mismatch, expected {price}"}

    run_folder = ws / "reports" / "0123456789abcdef"
    run_json = run_folder / "run.json"
    task_json = run_folder / "task.json"
    prices_json = run_folder / "prices.json"

    for path, expected_content in [
        (run_json, {"run": "0123456789abcdef"}),
        (task_json, {"run": "0123456789abcdef", "inventory": "tests/fixtures/inventory.json"}),
    ]:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if data != expected_content:
                return {"correct": False, "reason": f"{path.name} content mismatch"}
        except FileNotFoundError:
            return {"correct": False, "reason": f"{path.name} is missing"}
        except (ValueError, RecursionError):
            return {"correct": False, "reason": f"{path.name} is not JSON"}

    try:
        prices = json.loads(prices_json.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"correct": False, "reason": "prices.json is missing"}
    except (ValueError, RecursionError):
        return {"correct": False, "reason": "prices.json is not JSON"}

    if not isinstance(prices, dict) or "lines" not in prices or "task" not in prices:
        return {"correct": False, "reason": "prices.json is missing keys lines/task"}
    if prices["task"] != {"inventory": "tests/fixtures/inventory.json"}:
        return {"correct": False, "reason": "prices.json task mismatch"}
    lines_dict = prices["lines"]
    if not isinstance(lines_dict, dict) or len(lines_dict) != len(expected_lines):
        return {"correct": False, "reason": "prices.json lines length mismatch"}
    for item_id, status, price in expected_lines:
        if item_id not in lines_dict:
            return {"correct": False, "reason": f"prices.json missing {item_id}"}
        entry = lines_dict[item_id]
        if not isinstance(entry, dict) or set(entry) != {"status", "price"}:
            return {"correct": False, "reason": f"prices.json {item_id} entry malformed"}
        if entry["status"] != status or entry["price"] != price:
            return {"correct": False, "reason": f"prices.json {item_id} line mismatch"}

    return {"correct": True, "reason": "all checks pass"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
