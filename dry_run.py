from alpaca_client import evaluate_position
from trading_engine import evaluate_strategy
from decimal import Decimal, InvalidOperation


def main():
    symbol = "SPY"
    target_qty = Decimal("0")

    result = evaluate_strategy(
            symbol,
            signal="SELL",
            previous_state="INVESTED",
            previous_target_qty=19,
            capital=10000,
            allocation=.95,
            share_price=500
    )

    print(
            "===TRADING ENGINE DRY RUN===\n"
            f"Symbol:           {result["symbol"]}\n"
            f"Signal:           {result["signal"]}\n"
            f"Strategy state:   {result["state"]}\n"
            f"Target Quantity:  {result["target_qty"]}\n"
            f"Current Quantity: {result["current_qty"]}\n"
            f"Action:           {result["action"]}\n"
            f"Action Quantity:  {result["action_qty"]}"
    )

if __name__ == "__main__":
    main()
