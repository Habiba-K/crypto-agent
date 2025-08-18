import chainlit as cl
import httpx
import re

POPULAR_USDT_SYMBOLS = [
    "BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "ADAUSDT", "SOLUSDT",
    "DOGEUSDT", "AVAXUSDT", "DOTUSDT", "LINKUSDT", "MATICUSDT", "TRXUSDT",
    "LTCUSDT", "SHIBUSDT", "NEARUSDT", "ATOMUSDT", "FILUSDT", "XLMUSDT",
    "INJUSDT", "ARBUSDT"
]

@cl.on_chat_start
async def start():
    await cl.Message(
        content=(
            "Welcome! You can type commands like:\n"
            "- 'top 5' to get top 5 coins or any number\n"
            "- 'all' to get all USDT pairs\n"
            """- Or a symbol like  "BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "ADAUSDT", "SOLUSDT",
                "DOGEUSDT", "AVAXUSDT", "DOTUSDT", "LINKUSDT", "MATICUSDT", "TRXUSDT",
                "LTCUSDT", "SHIBUSDT", "NEARUSDT", "ATOMUSDT", "FILUSDT", "XLMUSDT",
                "INJUSDT", "ARBUSDT" to get its price."""
        )
    ).send()

@cl.on_message
async def handle_message(message: cl.Message):
    user_input = message.content.strip()

    # Try to extract 'top N' number
    top_match = re.search(r"top\s+(\d+)", user_input, flags=re.IGNORECASE)
    # Check if 'all' is anywhere
    all_match = re.search(r"\ball\b", user_input, flags=re.IGNORECASE)

    if top_match:
        count = int(top_match.group(1))
        count = min(count, len(POPULAR_USDT_SYMBOLS))
        symbols = POPULAR_USDT_SYMBOLS[:count]

        prices = []
        async with httpx.AsyncClient() as client:
            for symbol in symbols:
                url = f"https://api.binance.com/api/v3/ticker/price?symbol={symbol}"
                response = await client.get(url)
                if response.status_code == 200:
                    data = response.json()
                    prices.append(f"{symbol}: ${data['price']}")
                else:
                    prices.append(f"{symbol}: Price not found")

        await cl.Message(content=f"Top {count} USDT coins:\n" + "\n".join(prices)).send()

    elif all_match:
        url = "https://api.binance.com/api/v3/ticker/price"
        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            if response.status_code == 200:
                data = response.json()
                usdt_pairs = [item for item in data if item['symbol'].endswith('USDT')]
                pairs_text = [f"{item['symbol']}: ${item['price']}" for item in usdt_pairs]
                # Send in chunks of 50
                for i in range(0, len(pairs_text), 50):
                    await cl.Message(content="\n".join(pairs_text[i:i+50])).send()
            else:
                await cl.Message(content="Failed to fetch data from Binance.").send()

    else:
        # Extract a potential symbol from user input using regex: letters+digits, ends with USDT
        symbol_match = re.search(r"([A-Z0-9]{3,12}USDT)", user_input.upper())
        if symbol_match:
            symbol = symbol_match.group(1)
            url = f"https://api.binance.com/api/v3/ticker/price?symbol={symbol}"
            async with httpx.AsyncClient() as client:
                response = await client.get(url)
                if response.status_code == 200:
                    data = response.json()
                    await cl.Message(content=f"{symbol} price: ${data['price']}").send()
                else:
                    await cl.Message(content=f"Symbol '{symbol}' not found. Try BTCUSDT, ETHUSDT, etc.").send()
        else:
            await cl.Message(content=(
                "Couldn't understand your request.\n"
                "Try 'top 10', 'all', or a symbol like BTCUSDT."
            )).send()




# import chainlit as cl
# import requests

# @cl.on_chat_start
# async def start():
#     await cl.Message(
#         content="Welcome to the Live Cryptocurrency Price Checker! "
#                 "You can check the top 10 cryptocurrency prices or get the price of a specific coin."
#     ).send()

# @cl.on_message
# async def handle_message(message: cl.Message):
#     user_input = message.content.strip().upper()
#     if user_input == "TOP 10":
#         url = "https://api.binance.com/api/v3/ticker/price"
#         try:
#             response = requests.get(url)
#             data = response.json()
#             usdt_pairs = [c for c in data if c['symbol'].endswith('USDT')]
#             # Sort alphabetically (optional) or just take the first 10
#             top_10_usdt = usdt_pairs[:10]
#             top_10 = "\n".join([f"{c['symbol']}: ${c['price']} USDT" for c in top_10_usdt])            
#             await cl.Message(content=f"\nTop 10 Cryptocurrency Prices on Binance:\n{top_10}").send()
#         except requests.exceptions.RequestException as e:
#             await cl.Message(content=f"An error occurred while fetching data: {e}").send()
#     else:
#         url = f"https://api.binance.com/api/v3/ticker/price?symbol={user_input}"
#         try:
#             response = requests.get(url)
#             if response.status_code == 200:
#                 data = response.json()
#                 await cl.Message(content=f"\nPrice of {user_input} Price: ${data['price']} USDT").send()
#             else:
#                 await cl.Message(content=f"\n{user_input} is not a valid cryptocurrency symbol. try ETHBTC, LTCBTC, BNBBTC, NEOBTC etc ").send()
#         except requests.exceptions.RequestException as e:
#             await cl.Message(content=f"An error occurred while fetching data: {e}").send()



# CLI BASED CRYPTOCURRENCY PRICE CHECKER
# import requests

# def show_top_10_prices():
#     url = "https://api.binance.com/api/v3/ticker/price"
#     try:
#         response = requests.get(url)
#         response.raise_for_status()
#         data = response.json()

#         print("\n Top 10 Cryptocurrency Prices on Binance: \n")
#         for coin in data[:10]:
#             print(f"{coin['symbol']}: ${coin['price']} USDT")
#     except requests.exceptions.RequestException as e:
#         print(f"An error occurred while fetching data: {e}")

# def show_specific_coin_price(coin_symbol):
#     url = f"https://api.binance.com/api/v3/ticker/price?symbol={coin_symbol.upper()}"
#     try:
#         response = requests.get(url)
#         if response.status_code == 200:
#             data = response.json()

#         if 'price' in data:
#             print(f"\n {coin_symbol.upper()} Price: ${data['price']} USDT")
#         else:
#             print(f"\n {coin_symbol.upper()} is not a valid cryptocurrency symbol.")
#     except requests.exceptions.RequestException as e:
#         print(f"An error occurred while fetching data: {e}")

# def main():
#     print("Welcome to the Live Cryptocurrency Price Checker!")

#     show_top_10_prices()
#     while True:
#         user_input = input("\nEnter a cryptocurrency symbol(e.g., BTCUSDT) to check its price (or type 'exit' to quit): ").strip()
#         if user_input.lower() == 'exit':
#             print("Exiting the program. Goodbye!")
#             break
#         if user_input:
#             show_specific_coin_price(user_input)
#         else:
#             print("Please enter a valid cryptocurrency symbol.")

# if __name__ == "__main__":
#     main()
