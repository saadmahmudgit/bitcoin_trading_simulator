import json
import threading
import websocket

def bitcoin_price(account):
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
                bitcoin_price.previous = bitcoin_price.latest
                bitcoin_price.latest = float(data["price"])     # update BTC price value
                account.counter +=1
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

    return (bitcoin_price.latest,bitcoin_price.previous)                                 # return latest BTC price

class Balances:
    def __init__(self):
        self.starting_balance = 1000000
        self.line = "-"*30
        self.counter = 0

        self.RED = "\033[31m"
        self.GREEN = "\033[32m"
        self.YELLOW = "\033[33m"
        self.RESET = "\033[0m"
        
        self.USD_balance = 1000000
        self.USD_balance_previous = 1000000
        self.USD_dollar_change = self.USD_balance - self.USD_balance_previous
        
        try:
            self.USD_percent_change = self.USD_dollar_change / self.USD_balance_previous * 100
        except (ZeroDivisionError):
            self.USD_percent_change = None
            
        self.BTC_balance = 0
        self.BTC_balance_previous = 0
        self.BTC_dollar_change = self.BTC_balance - self.BTC_balance_previous
        
        try:
            self.BTC_percent_change = self.BTC_dollar_change / self.BTC_balance_previous * 100
        except (ZeroDivisionError):
                    self.BTC_percent_change = None

        self.total_value = self.USD_balance + self.BTC_balance
        self.total_value_previous = 0
        self.total_value_dollar_change = self.total_value - self.total_value_previous
        
        try:
            self.total_value_percent_change = self.total_value_dollar_change / self.total_value_previous * 100
        except (ZeroDivisionError):
                    self.total_value_percent_change = None

    def show_status_menu(self, latest, previous):
        bitcoin_price_dollar_change = latest - previous
        bitcoin_price_percent_change = (bitcoin_price_dollar_change/previous)*100
        
        print(self.line)
        print(f"USD: {self.USD_balance}")
        print(f"BTC: {self.BTC_balance}   |   {self.BTC_dollar_change}   |   {self.BTC_percent_change}%")
        print(self.line)
        if bitcoin_price_dollar_change > 0:
            print(f"{self.GREEN}Bitcoin price: {latest}   |   {bitcoin_price_dollar_change}   |   {bitcoin_price_percent_change}{self.RESET}")
        else:
            print(f"{self.RED}Bitcoin price: {latest}   |   {bitcoin_price_dollar_change}   |   {bitcoin_price_percent_change}{self.RESET}")
        print(self.line)

    def buy(self, n: float, latest, previous):
        # USD -= n * price
        # BTC += n
        self.USD_balance_previous = self.USD_balance
        self.USD_balance -= n * latest
        
        self.BTC_balance_previous = self.BTC_balance
        self.BTC_balance += n
        
        print(f"{n} BTC bought at {latest} USD")
        print(self.line)
        print(f"USD: {self.RED}{self.USD_balance}   |   {self.USD_dollar_change}   |   {self.USD_percent_change}{self.RESET}%")
        print(f"BTC: {self.GREEN}{self.BTC_balance}   |   {self.BTC_dollar_change}   |   {self.BTC_percent_change}{self.RESET}%\n")        

    def sell(self, n: float, latest, previous):
        # USD += n * price
        # BTC -= n
        self.USD_balance_previous = self.USD_balance
        self.USD_balance += n * latest
        
        self.BTC_balance_previous = self.BTC_balance
        self.BTC_balance -= n        
        
        print(f"{n} BTC sold at {latest} USD")
        print(self.line)
        print(f"USD: {self.GREEN}{self.USD_balance}   |   {self.USD_dollar_change}   |   {self.USD_percent_change}{self.RESET}%")
        print(f"BTC: {self.RED}{self.BTC_balance}   |   {self.BTC_dollar_change}   |   {self.BTC_percent_change}{self.RESET}%\n")

def choice(account,latest,previous):
    valid_input = False
    while not valid_input:
        prompt = input("  (b) buy   |   (s) sell   |   (r) refresh   |   (e) end\n").lower()
        if prompt.startswith("b"):
            n = float(prompt.strip("b"))
            if account.USD_balance > n*bitcoin_price.latest:
                valid_input = True
                account.buy(n,latest,previous)
            
        elif prompt.startswith("s"): 
            n = float(prompt.strip("s"))
            if account.BTC_balance >= n:
                valid_input = True
                account.sell(n,latest,previous)
            # Sell
            
        elif prompt == "e":
            valid_input = True
            print(f"Your closing balance is:\nUSD: {account.USD_balance}\nBTC: {account.BTC_balance}\nTotal value: {account.total_value}")
            profit = account.total_value - account.starting_balance
            if profit>0:
                print(f"Congratulations, you made ${account.GREEN}{profit}{account.RESET}")
                break
            else:
                print(f"Better luck next time, you lost ${account.RED}{profit}{account.RESET}")
                break
            
        elif prompt == "r":
            account.show_status_menu(bitcoin_price.latest, bitcoin_price.previous)
            
        else:
            pass

def main():
    account = Balances()
    bitcoin_price(account)
    print("Waiting for BTC price initialisation...")
    
    while account.counter>=2:
        # RUN LOOP
        account.show_status_menu(bitcoin_price.latest,bitcoin_price.previous)
        choice(account,bitcoin_price.latest,bitcoin_price.previous)
        
        

if __name__ == "__main__":
    main()

