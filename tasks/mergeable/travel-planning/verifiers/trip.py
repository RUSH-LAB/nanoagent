"""The student's flight and hotel choice (src/plugin/tools.py: search_flights, search_hotels, check_budget) on the
trip the message describes, the answer lines written from it, and the check of the final reply's <answer> block."""

import json
import re
from pathlib import Path


def plan(destination, budget, flight_id, hotel_nights, flights, hotels):
    """flights: [(id, price)]; hotels: [(name, city, nightly price)] in the order listed. Returns (flight, hotel,
    total, within budget)."""
    selected = next((flight for flight in flights if flight[0] == flight_id), None)
    if selected is None:
        raise ValueError(f"Preferred flight {flight_id} not found")
    destination_hotels = [hotel for hotel in hotels if hotel[1] == destination]
    if not destination_hotels:
        raise ValueError(f"No hotels found in {destination}")
    max_nightly_price = (budget - selected[1]) / hotel_nights
    hotel = next((hotel for hotel in destination_hotels if hotel[2] <= max_nightly_price), None)
    if hotel is None:
        hotel = min(destination_hotels, key=lambda h: h[2])
    total_cost = selected[1] + hotel[2] * hotel_nights
    return selected[0], hotel[0], total_cost, total_cost <= budget


def expected(destination, budget, currency, flight_id, hotel_nights, flights, hotels):
    flight, hotel, total, within = plan(destination, budget, flight_id, hotel_nights, flights, hotels)
    return [f"Flight: {flight}", f"Hotel: {hotel}", f"Nights: {hotel_nights}", f"Total: {total:.2f} {currency}",
            f"Within budget: {'yes' if within else 'no'}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [re.sub(r"\s+", " ", line.strip()) for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for number, want in enumerate(expected_lines, start=1):
        got = lines[number - 1] if number <= len(lines) else None
        if got is None or got.casefold() != want.casefold():
            return {"correct": False, "reason": f"line {number} is {got!r}, expected {want!r}"}
    if len(lines) != len(expected_lines):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, expected {len(expected_lines)}"}
    return {"correct": True, "reason": "the flight, hotel, nights and total are right"}
