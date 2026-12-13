import json
import threading
import websocket
counter = 0

def bitcoin_price():
    if not hasattr(bitcoin_price, "ws"):
        bitcoin_price.previous = None
        bitcoin_price.latest = None                             # init variable for BTC price
        bitcoin_price.ready = threading.Event()

        def on_open(ws):
            ws.send(json.dumps({
                "type": "subscribe",
                "product_ids": ["BTC-USD"],
                "channels": ["ticker"],
            }))

        def on_message(ws, message):
            data = json.loads(message)
            if data.get("type") == "ticker":                    # verify that its a price update
                global counter
                bitcoin_price.previous = bitcoin_price.latest
                bitcoin_price.latest = float(data["price"])     # update BTC price value
                counter +=1
                bitcoin_price.ready.set()

        bitcoin_price.ws = websocket.WebSocketApp(
            "wss://ws-feed.exchange.coinbase.com",
            on_open=on_open,
            on_message=on_message,
        )
        threading.Thread(                                       # create a background thread (working in background functions)
            target=bitcoin_price.ws.run_forever, daemon=True    # run this function indefinitely & allow python to exit without finishing
        ).start()                                               # start func

    if not bitcoin_price.ready.wait(timeout=10):                # wait up to 10 secs for first BTC price
        raise TimeoutError("No Bitcoin price received")

    return bitcoin_price.latest                                 # return latest BTC price

class Balances:
    def __init__(self):
        self.starting_balance = 1000000
        self.line = "-"*30

        self.RED = "\033[31m"
        self.GREEN = "\033[32m"
        self.YELLOW = "\033[33m"
        self.RESET = "\033[0m"
        
        self.USD_balance = 1000000
        self.USD_balance_previous = 1000000
        self.USD_dollar_change = self.USD_balance - self.USD_balance_previous
        self.USD_percent_change = self.USD_dollar_change / self.USD_balance_previous * 100

        self.BTC_balance = 0
        self.BTC_balance_previous = 0
        self.BTC_dollar_change = self.BTC_balance - self.BTC_balance_previous
        self.BTC_percent_change = self.BTC_dollar_change / self.BTC_balance_previous * 100

        self.total_value = self.USD_balance + self.BTC_balance
        self.total_value_previous = 0
        self.total_value_dollar_change = self.total_value - self.total_value_previous
        self.total_value_percent_change = self.total_value_dollar_change / self.total_value_previous * 100

    def show_status(self, bitcoin_price.latest, bitcoin_price.previous):
        bitcoin_price_dollar_change = bitcoin_price.latest - bitcoin_price.previous
        bitcoin_price_percent_change = (bitcoin_price_dollar_change/bitcoin_price.previous)*100
        
        print(self.line)
        print(f"USD: {self.USD_balance}")
        print(f"BTC: {self.BTC_balance}   |   {self.BTC_dollar_change}   |   {self.BTC_percent_change}%")
        print(self.line)
        if bitcoin_price_dollar_change > 0:
            print(f"{self.GREEN}Bitcoin price: {bitcoin_price.latest}   |   {bitcoin_price_dollar_change}   |   {bitcoin_price_percent_change}{self.RESET}")
        else:
            print(f"{self.RED}Bitcoin price: {bitcoin_price.latest}   |   {bitcoin_price_dollar_change}   |   {bitcoin_price_percent_change}{self.RESET}")
        print(self.line)

    def buy(self, n: float, bitcoin_price.latest, bitcoin_price.previous):
        print(f"{n} BTC bought at {bitcoin_price.latest} USD")
        print(self.line)
        print(f"USD: {self.RED}{self.USD_balance}   |   {self.USD_dollar_change}   |   {self.USD_percent_change}{self.RESET}%")
        print(f"BTC: {self.GREEN}{self.BTC_balance}   |   {self.BTC_dollar_change}   |   {self.BTC_percent_change}{self.RESET}%\n")        



    def sell(self, n: float, bitcoin_price.latest, bitcoin_price.previous):
        print(f"{n} BTC sold at {bitcoin_price.latest} USD")
        print(self.line)
        print(f"USD: {self.GREEN}{self.USD_balance}   |   {self.USD_dollar_change}   |   {self.USD_percent_change}{self.RESET}%")
        print(f"BTC: {self.RED}{self.BTC_balance}   |   {self.BTC_dollar_change}   |   {self.BTC_percent_change}{self.RESET}%\n")

def choice(account,bitcoin_price.latest,bitcoin_price.previous):
    valid_input = False
    while not valid_input:
        prompt = input("  (b) buy   |   (s) sell   |   (r) refresh   |   (e) end\n").lower()
        if prompt.startswith("b"):
            n = float(prompt.strip("b"))
            valid_input = True
            account.buy(n,bitcoin_price.latest,bitcoin_price.previous)
            
        elif prompt.startswith("s"):
            n = float(prompt.strip("s"))
            valid_input = True
            account.sell(n,bitcoin_price.latest,bitcoin_price.previous)
            # Sell
            
        elif prompt == "e":
            valid_input = True
            # End
            
        elif prompt == "r":
            show_status()
            
        else:
            pass

    
def initialise(x):
    x = 0

def main():
    account = Balances()
    initialise(counter)

    print("Waiting for BTC price initialisation...")
    while counter>=1:
        print(line)
        print(f"USD: {USD_balance}\nBTC: {BTC_balance}")
        print(line)
        if dollar_change > 0:
            print(f"{GREEN}Bitcoin price: {bitcoin_price.latest}   |   {dollar_change}   |   {percent_change}{RESET}")
        else:
            print(f"{RED}Bitcoin price: {bitcoin_price.latest}   |   {dollar_change}   |   {percent_change}{RESET}")
        print(line)
        









        user = input()
        if user:
            print(bitcoin_price())

if __name__ == "__main__":
    main()

