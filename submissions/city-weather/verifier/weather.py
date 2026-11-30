from .checks import date_problem, names_problem, result


def verify_input(value):
    problem = date_problem(value)
    return result(False, problem) if problem else result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    cities = output_value.cities
    problem = names_problem(cities)
    if output_value.date != input_value.date:
        problem = "date is not the day asked for"
    elif not cities:
        problem = "no city's weather is given"
    elif [city.city for city in cities] != sorted(city.city for city in cities):
        problem = "cities are not by name"
    for city in cities:
        if not problem and city.temperature_min_c > city.temperature_max_c:
            problem = f"{city.city}'s lowest temperature is above its highest"
        if not problem and city.precipitation_mm < 0:
            problem = f"{city.city}'s precipitation is below zero"
    if problem:
        return result(False, problem)
    return result(True, f"{len(cities)} cities' weather on {output_value.date}")
