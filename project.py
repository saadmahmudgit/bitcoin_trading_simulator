import json
import threading
import websocket

def bitcoin_price(account):
    if not hasattr(bitcoin_price, "ws"):
        bitcoin_price.previous = 0
        bitcoin_price.latest = 0                             # init variable for BTC price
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
        self.starting_balance = 1000000.00
        self.line = "-"*30
        self.counter = 0

        self.RED = "\033[31m"
        self.GREEN = "\033[32m"
        self.YELLOW = "\033[33m"
        self.RESET = "\033[0m"
        
        self.USD_balance = 1000000.00
        self.USD_balance_previous = 1000000.00
        self.USD_dollar_change = self.USD_balance - self.USD_balance_previous
        
        try:
            self.USD_percent_change = self.USD_dollar_change / self.USD_balance_previous * 100
        except (ZeroDivisionError):
            self.USD_percent_change = 0

        self.BTC_amount = 0
        self.BTC_amount_previous = 0
        self.BTC_balance = 0
        self.BTC_balance_previous = 0
        self.BTC_dollar_change = self.BTC_balance - self.BTC_balance_previous

        
        
        try:
            self.BTC_percent_change = self.BTC_dollar_change / self.BTC_balance_previous * 100
        except (ZeroDivisionError):
            self.BTC_percent_change = 0

        self.total_value = self.USD_balance
        self.total_value_previous = self.total_value
        self.total_value_dollar_change = self.total_value - self.total_value_previous
        
        self.last_displayed_price = 0
        
        try:
            self.total_value_percent_change = self.total_value_dollar_change / self.total_value_previous * 100
        except (ZeroDivisionError):
            self.total_value_percent_change = 0

    def calc_change(self):
        self.USD_dollar_change = self.USD_balance - self.USD_balance_previous
        try:
            self.USD_percent_change = self.USD_dollar_change / self.USD_balance_previous * 100
        except (ZeroDivisionError):
            self.USD_percent_change = 0
        
       
        self.BTC_dollar_change = self.BTC_balance - self.BTC_balance_previous
        self.BTC_amount_previous = self.BTC_amount
        
        try:
            self.BTC_percent_change = self.BTC_dollar_change / self.BTC_balance_previous * 100
        except (ZeroDivisionError):
            self.BTC_percent_change = 0            
        self.total_value_dollar_change = self.total_value - self.total_value_previous
        
        try:
            self.total_value_percent_change = self.total_value_dollar_change / self.total_value_previous * 100
        except (ZeroDivisionError):
            self.total_value_percent_change = 0            
            
            
                    
    def show_status_menu(self, latest, previous):
        previous = self.last_displayed_price

        if previous == 0:
            bitcoin_price_dollar_change = 0
            bitcoin_price_percent_change = 0
        else:
            bitcoin_price_dollar_change = latest - previous
            bitcoin_price_percent_change = bitcoin_price_dollar_change / previous * 100
        
        self.BTC_balance_previous = self.BTC_balance
        self.BTC_balance = self.BTC_amount * latest
        
        self.total_value_previous = self.total_value
        self.total_value = self.USD_balance + self.BTC_balance
        self.calc_change()
        
        print(self.line+"\n")
        print("Balance:\n")
        print(f"USD: ${self.USD_balance:,.2f}")
        if self.BTC_dollar_change > 0:
            print(f"BTC: {self.BTC_amount} = $({self.BTC_balance:,.2f}) {self.RESET}   |   Change: +{self.GREEN}${self.BTC_dollar_change:,.2f}{self.RESET}   |   % Change: +{self.GREEN}{self.BTC_percent_change:,.2f}{self.RESET}%\n")
        elif self.BTC_dollar_change < 0:
            print(f"BTC: {self.BTC_amount} = $({self.BTC_balance:,.2f}){self.RESET}   |   Change: -{self.RED}${self.BTC_dollar_change:,.2f}{self.RESET}   |   % Change: -{self.RED}{self.BTC_percent_change:,.2f}{self.RESET}%\n")
        else:
            print(f"BTC: {self.BTC_amount} = $({self.BTC_balance:,.2f}){self.RESET}   |   Change: {self.YELLOW}${self.BTC_dollar_change:,.2f}{self.RESET}   |   % Change: {self.YELLOW}{self.BTC_percent_change:,.2f}{self.RESET}%\n") 
        if self.total_value_dollar_change > 0:
            print(f"Wallet value: ${self.total_value:,.2f}{self.RESET}   |   Change: +{self.GREEN}${self.total_value_dollar_change:,.2f}{self.RESET}   |   % Change: +{self.GREEN}{self.total_value_percent_change:,.2f}{self.RESET}%")
        elif self.total_value_dollar_change < 0:
            print(f"Wallet value: ${self.total_value:,.2f}{self.RESET}   |   Change: -{self.RED}${self.total_value_dollar_change:,.2f}{self.RESET}   |   % Change: -{self.RED}{self.total_value_percent_change:,.2f}{self.RESET}%")
        else:
            print(f"Wallet value: ${self.total_value:,.2f}{self.RESET}   |   Change: {self.YELLOW}${self.total_value_dollar_change:,.2f}{self.RESET}   |   % Change: {self.YELLOW}{self.total_value_percent_change:,.2f}{self.RESET}%")       
        print(self.line)
        if bitcoin_price_dollar_change > 0:
            print(f"{self.GREEN}Bitcoin price: {latest}{self.RESET}   |   Change: +{self.GREEN}${bitcoin_price_dollar_change:,.2f}{self.RESET}   |   % Change: +{self.GREEN}{bitcoin_price_percent_change:,.2f}{self.RESET}")
        elif bitcoin_price_dollar_change < 0:
            print(f"{self.RED}Bitcoin price: {latest}{self.RESET}   |   Change: -{self.RED}${bitcoin_price_dollar_change:,.2f}{self.RESET}   |   % Change: -{self.RED}{bitcoin_price_percent_change:,.2f}{self.RESET}")
        else:
            print(f"{self.YELLOW}Bitcoin price: {latest}{self.RESET}   |   Change: {self.YELLOW}${bitcoin_price_dollar_change:,.2f}{self.RESET}   |   % Change: {self.YELLOW}{bitcoin_price_percent_change:,.2f}%{self.RESET}")
        print(self.line)
        self.last_displayed_price = latest

    def buy(self, n: float, latest, previous):
        print("\n"*10)
        # USD -= n * price
        # BTC += n
        self.USD_balance_previous = self.USD_balance
        self.USD_balance -= n * latest
        
        self.BTC_amount_previous = self.BTC_amount
        self.BTC_amount += n
        self.BTC_balance_previous = self.BTC_balance
        self.BTC_balance = self.BTC_amount * latest

        self.total_value_previous = self.total_value
        self.total_value = self.USD_balance + self.BTC_amount * latest
        self.calc_change()
        print("\n"*10)
        print(f"{n} BTC bought at {latest} USD")
        print(self.line)
        print(f"USD: ${self.USD_balance}   |   Change: -{self.RED}${self.USD_dollar_change:,.2f}{self.RESET}   |   % Change: -{self.RED}{self.USD_percent_change:,.2f}{self.RESET}%")
        print(f"BTC: {self.BTC_amount} = $({self.BTC_balance:,.2f})   |   Change: +{self.GREEN}${self.BTC_dollar_change:,.2f}{self.RESET}   |   % Change: +{self.GREEN}{self.BTC_percent_change:,.2f}{self.RESET}%\n")
        

    def sell(self, n: float, latest, previous):
        print("\n"*10)
        # USD += n * price
        # BTC -= n
        self.USD_balance_previous = self.USD_balance
        self.USD_balance += n * latest
        
        self.BTC_amount_previous = self.BTC_amount
        self.BTC_amount -= n   
        self.BTC_balance_previous = self.BTC_balance
        self.BTC_balance = self.BTC_amount * latest

        self.total_value_previous = self.total_value
        self.total_value = self.USD_balance + self.BTC_balance
        self.calc_change()     
        
        print("\n"*10)
        print(f"{n} BTC sold at {latest} USD")
        print(self.line)
        print(f"USD: @{self.USD_balance:,.2f}   |   Change: +{self.GREEN}${self.USD_dollar_change:,.2f}{self.RESET}   |   % Change: {self.GREEN}+{self.USD_percent_change:,.2f}{self.RESET}%")
        print(f"BTC: {self.BTC_amount} = $({self.BTC_balance:,.2f})   |   Change: -{self.RED}${self.BTC_dollar_change:,.2f}{self.RESET}   |   % Change: {self.RED}-{self.BTC_percent_change:,.2f}{self.RESET}%\n")
        
def validate_amount(prompt):
    n = float(prompt[1:].strip())

    if not 0 < n < float("inf"):
        raise ValueError("Amount must be positive and finite")

    return n

def choice(account):
    valid_input = False
    while not valid_input:
        prompt = input("\n\n  (b)(x) buy   |   (s)(x) sell   |   (m) balance/price   |   (x) exit\n").lower()
        if prompt.startswith("b"):
            try:    
                n = validate_amount(prompt)
                price = bitcoin_price.latest
                if account.USD_balance >= n * price:
                    valid_input = True
                    account.buy(n,price,bitcoin_price.previous)
                else:
                    print("Error: Insufficient funds")
            except (ValueError):
                pass
                
        elif prompt.startswith("s"): 
            try:
                n = validate_amount(prompt)
                price = bitcoin_price.latest
                if account.BTC_balance >= n:    
                    valid_input = True
                    account.sell(n,price,bitcoin_price.previous)
                else:
                    print("Error: Insufficient funds")
                # Sell
            except (ValueError):
                print("Please enter in the form of (b/s)[number], e.g. to buy 1 BTC, type 'b1'")
                print("To view balance and current BTC price, type 'm'")
                print("To end trading simulation, type 'x'")
            
        elif prompt == "x":
            validity = False
            while not validity:
                confirmation = input("Are you sure you would like to end the trading simulation? (y/n)").lower()
                if confirmation == "y":
                    validity = True
                    price = bitcoin_price.latest
                    account.total_value = account.USD_balance + account.BTC_balance * price
                    valid_input = True
                    print(f"Your closing balance is:\nUSD: {account.USD_balance}\nBTC: {account.BTC_balance}\nTotal value: {account.total_value}")
                    profit = account.total_value - account.starting_balance
                    if profit>0:
                        print(f"Congratulations, you made ${account.GREEN}{profit:,.2f}{account.RESET}")
                        return True
                    elif profit<0:
                        print(f"Better luck next time, you lost ${account.RED}{abs(profit):,.2f}{account.RESET}")
                        return True
                    else:
                        print(f"Did you even trade once...?")
                        return True
                elif confirmation == "n":
                    print("Returning to simulation...")
                    validity = True
                else:
                    print("please enter 'y' or 'n'")
                
                
            
        elif prompt == "m":
            print("\n"*10)
            account.show_status_menu(bitcoin_price.latest, bitcoin_price.previous)
            
        else:
            pass

def main():
    account = Balances()
    print("Waiting for BTC price initialisation...")
    bitcoin_price(account)
    #Loop the main menu and options
    while True:
        print("\n"*10)
        account.show_status_menu(bitcoin_price.latest, bitcoin_price.previous)

        if choice(account):
            break
        
        

if __name__ == "__main__":
    main()