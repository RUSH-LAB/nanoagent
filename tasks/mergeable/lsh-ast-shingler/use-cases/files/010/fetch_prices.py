import asyncio
import json

import aiohttp

SYMBOLS = ["BTC", "ETH", "SOL"]
URL = "https://api.coinbase.com/v2/prices/{}-USD/spot"


async def fetch(session, symbol):
    async with session.get(URL.format(symbol), timeout=aiohttp.ClientTimeout(total=10)) as response:
        response.raise_for_status()
        data = await response.json()
        return symbol, float(data["data"]["amount"])


async def main():
    async with aiohttp.ClientSession() as session:
        results = await asyncio.gather(*(fetch(session, s) for s in SYMBOLS), return_exceptions=True)
    prices = {}
    for result in results:
        if isinstance(result, Exception):
            print("failed:", result)
            continue
        symbol, price = result
        prices[symbol] = price
    with open("prices.json", "w") as out:
        json.dump(prices, out, indent=2)


if __name__ == "__main__":
    asyncio.run(main())
