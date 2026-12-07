import unittest
from decimal import Decimal
from trading_engine import evaluate_strategy
from unittest.mock import patch, MagicMock
from alpaca.common.exceptions import APIError

class TestTradingEngine(unittest.TestCase):
    @patch("trading_engine.evaluate_position")
    def test_evaluate_strategy_valid(self, mock_evaluate_position):

        symbol = "SPY"
        capital = 10000
        allocation = .95

        cases = [
                ("BUY", "OUT", 0, 500, 0, 19, "INVESTED", "BUY", 19),
                ("HOLD", "INVESTED", 19, 600, 19, 19, "INVESTED", "HOLD", 0),
                ("SELL", "INVESTED", 19, 600, 19, 0, "OUT", "SELL", 19),
                ("HOLD", "OUT", 0, 500, 0, 0, "OUT", "HOLD", 0),
                ("HOLD", "INVESTED", 19, 600, 15, 19, "INVESTED", "BUY", 4)
        ]

        for signal, state, previous_target_qty, share_price, current_qty, target_qty, expected_state, action, action_qty in cases:
            with self.subTest(
                signal=signal,
                state=state,
                previous_target_qty=previous_target_qty,
                share_price=share_price,
                current_qty=current_qty,
                target_qty=target_qty,
                expected_state=expected_state,
                action=action,
                action_qty=action_qty
            ):
                mock_evaluate_position.reset_mock()
                mock_evaluate_position.return_value = {
                            "symbol": symbol,
                            "target_qty": Decimal(str(target_qty)),
                            "current_qty": Decimal(str(current_qty)),
                            "action": action,
                            "action_qty": Decimal(str(action_qty))
                }
                new_dict = evaluate_strategy(
                            symbol = symbol,
                            signal = signal,
                            previous_state = state,
                            previous_target_qty = previous_target_qty,
                            capital = capital,
                            allocation = allocation,
                            share_price = share_price
                )

                self.assertEqual(new_dict["symbol"], symbol)
                self.assertEqual(new_dict["signal"], signal)
                self.assertEqual(new_dict["state"], expected_state)
                self.assertEqual(new_dict["target_qty"], target_qty)
                self.assertEqual(new_dict["current_qty"], current_qty)
                self.assertEqual(new_dict["action"], action)
                self.assertEqual(new_dict["action_qty"], action_qty)

    @patch("trading_engine.evaluate_position")
    def test_evaluate_strategy_invalid_signl(self, mock_evaluate_position):

        with self.assertRaises(ValueError):
            evaluate_strategy(
                symbol="SPY",
                signal="INVALID",
                previous_state="OUT",
                previous_target_qty=0,
                capital=10000,
                allocation=.95,
                share_price=500
            )

        mock_evaluate_position.assert_not_called()

    @patch("trading_engine.evaluate_position")
    def test_evaluate_strategy_invalid_target(self, mock_evaluate_position):

        with self.assertRaises(ValueError):
            evaluate_strategy(
                symbol="SPY",
                signal="BUY",
                previous_state="OUT",
                previous_target_qty=-5,
                capital=10000,
                allocation=.95,
                share_price=500
            )

        mock_evaluate_position.assert_not_called()

    @patch("trading_engine.evaluate_position")
    def test_evaluate_strategy_api_failure(self, mock_evaluate_position):

        mock_evaluate_position.side_effect = APIError("API unavailable")

        with self.assertRaises(APIError):
            evaluate_strategy(
                symbol="SPY",
                signal="BUY",
                previous_state="OUT",
                previous_target_qty=0,
                capital=10000,
                allocation=.95,
                share_price=500
            )

        mock_evaluate_position.assert_called_once_with("SPY", 19)
