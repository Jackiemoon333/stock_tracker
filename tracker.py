import requests
import schedule
import time
from datetime import datetime

# --- Your portfolio: ticker -> number of shares you own ---
portfolio = {
    "AAPL": 10,
    "AXP": 1,
    "TSLA": 10,
    "JNJ": 1,
    "DAL": 2,
    "NVDA": 10,
    "AMZN": 2,
    "CPNG": 10,
    "BE": 5,
    "CVX": 2
}

def get_stock_data(ticker):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers)
    data = response.json()

    meta = data["chart"]["result"][0]["meta"]

    price = meta["regularMarketPrice"]
    prev_close = meta["chartPreviousClose"]
    name = meta.get("longName", ticker)

    change = price - prev_close
    change_pct = (change / prev_close) * 100

    return name, price, change, change_pct

GREEN = "\033[92m"
RED   = "\033[91m"
BOLD  = "\033[1m"
RESET = "\033[0m"

print(f"\n{'Company':<30} {'Price':>10} {'Change':>10} {'%':>8} {'Shares':>8} {'Value':>12} {'Day P&L':>12}")
print("-" * 96)

total_value    = 0
total_day_pnl  = 0

for ticker, shares in portfolio.items():
    name, price, change, change_pct = get_stock_data(ticker)

    value    = price * shares        # what your holding is worth right now
    day_pnl  = change * shares       # how much you made/lost today on this stock

    total_value   += value
    total_day_pnl += day_pnl

    color = GREEN if change >= 0 else RED

    print(f"{color}{name:<30} ${price:>9.2f} {change:>+10.2f} {change_pct:>+8.2f}% {shares:>8.2f} ${value:>11.2f} ${day_pnl:>+11.2f}{RESET}")

def run_tracker():
    # Only run Monday–Friday between 9am and 4pm
    now = datetime.now()
    if now.weekday() >= 5:
        print(f"[{now.strftime('%H:%M')}] Market closed — weekend.")
        return
    if not (8 <= now.hour < 15):
        print(f"[{now.strftime('%H:%M')}] Market closed — outside trading hours.")
        return

    print(f"\n--- Update: {now.strftime('%A %b %d, %Y  %H:%M')} ---")
    print(f"\n{'Company':<30} {'Price':>10} {'Change':>10} {'%':>8} {'Shares':>8} {'Value':>12} {'Day P&L':>12}")
    print("-" * 96)

    total_value   = 0
    total_day_pnl = 0

    for ticker, shares in portfolio.items():
        name, price, change, change_pct = get_stock_data(ticker)
        value   = price * shares
        day_pnl = change * shares
        total_value   += value
        total_day_pnl += day_pnl
        color = GREEN if change >= 0 else RED
        print(f"{color}{name:<30} ${price:>9.2f} {change:>+10.2f} {change_pct:>+8.2f}% {shares:>8.3f} ${value:>11.2f} ${day_pnl:>+11.2f}{RESET}")

    summary_color = GREEN if total_day_pnl >= 0 else RED
    print("-" * 96)
    print(f"{BOLD}{summary_color}{'TOTAL':<30} {'':>10} {'':>10} {'':>8} {'':>8} ${total_value:>11.2f} ${total_day_pnl:>+11.2f}{RESET}")

# --- Run once immediately, then every hour ---
run_tracker()
schedule.every(1).hours.do(run_tracker)

print("\nTracker running. Press Ctrl+C to stop.\n")

while True:
    schedule.run_pending()
    time.sleep(60)  # check every 60 seconds whether a job is due