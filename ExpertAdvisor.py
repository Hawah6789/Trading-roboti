import datetime
import matplotlib.pyplot as plt
import os

# =========================
# SETTINGS / PROTECTION
# =========================
MAX_RISK_PERCENT = 2  # hard safety cap

journal_file = "trading_journal.txt"
equity_file = "equity_curve.txt"

# =========================
# INPUTS
# =========================
account_size = float(input("Enter account size ($): "))
risk_percent = float(input("Risk %: "))

# RISK PROTECTION
if risk_percent > MAX_RISK_PERCENT:
    print("\n❌ TRADE BLOCKED: Risk too high!")
    print(f"Max allowed risk is {MAX_RISK_PERCENT}%")
    exit()

entry_price = float(input("Entry price: "))
stop_loss_price = float(input("Stop loss price: "))
take_profit_price = float(input("Take profit price (optional, can be 0): "))

pip_value_per_lot = float(input("Pip value per 1 lot ($): "))

# =========================
# PIP CALCULATION (SMART)
# =========================
pip_size = 0.01  # XAUUSD default small pip move (broker dependent)

stop_loss_pips = abs(entry_price - stop_loss_price) / pip_size
take_profit_pips = abs(take_profit_price - entry_price) / pip_size if take_profit_price != 0 else 0

# =========================
# RISK CALCULATION
# =========================
risk_amount = account_size * (risk_percent / 100)

lot_size = risk_amount / (stop_loss_pips * pip_value_per_lot)

reward_amount = 0
rr_ratio = 0

if take_profit_pips > 0:
    rr_ratio = take_profit_pips / stop_loss_pips
    reward_amount = risk_amount * rr_ratio

# =========================
# WIN RATE TRACKING
# =========================
if not os.path.exists(equity_file):
    with open(equity_file, "w") as f:
        f.write("")

def get_win_rate():
    wins = 0
    losses = 0

    with open(journal_file, "r") as f:
        for line in f:
            if "RESULT: WIN" in line:
                wins += 1
            elif "RESULT: LOSS" in line:
                losses += 1

    total = wins + losses
    if total == 0:
        return 0
    return (wins / total) * 100

# =========================
# DISPLAY TRADE PLAN
# =========================
print("\n========== TRADE PLAN ==========")
print(f"Account Size: ${account_size}")
print(f"Risk: ${risk_amount}")
print(f"Stop Loss: {stop_loss_pips:.2f} pips")
print(f"Take Profit: {take_profit_pips:.2f} pips")
print(f"Lot Size: {lot_size:.4f}")

if rr_ratio > 0:
    print(f"RR Ratio: 1:{rr_ratio:.2f}")

print(f"Win Rate: {get_win_rate():.2f}%")

# =========================
# EQUITY CURVE LOGGING
# =========================
with open(equity_file, "a") as f:
    f.write(f"{datetime.datetime.now()} | {account_size}\n")

# =========================
# JOURNAL ENTRY
# =========================
log = f"""
TIME: {datetime.datetime.now()}
ACCOUNT: {account_size}
RISK %: {risk_percent}
RISK $: {risk_amount}
ENTRY: {entry_price}
SL: {stop_loss_price}
TP: {take_profit_price}
SL PIPS: {stop_loss_pips}
TP PIPS: {take_profit_pips}
LOT SIZE: {lot_size}
RR: {rr_ratio}
-------------------------
"""

with open(journal_file, "a") as f:
    f.write(log)

# =========================
# EQUITY CURVE GRAPH
# =========================
equity = []

with open(equity_file, "r") as f:
    for line in f:
        try:
            equity.append(float(line.split("|")[1]))
        except:
            pass

if len(equity) > 1:
    plt.plot(equity)
    plt.title("Equity Curve")
    plt.xlabel("Trades")
    plt.ylabel("Account Size")
    plt.show()

# =========================
# MT5 PLACEHOLDER
# =========================
print("\n[MT5 STATUS] Ready (not connected)")
print("Future: connect via MetaTrader5 Python API")