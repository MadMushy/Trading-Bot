import unittest
import tempfile
import json
from pathlib import Path
from state_manager import save_strategy_state

class TestSaveStrategyState(unittest.TestCase):

    def test_save_strategy_state_valid(self):

        test_cases = [
            ("SPY", "INVESTED", 19, "SPY"),
            ("SPY", "INVESTED", 0, "SPY"),
            ("SPY", "OUT", 0, "SPY"),
            (" SPY ", "INVESTED", 19, "SPY")
        ]

        for symbol, state, target_qty, expected_symbol in test_cases:
            with self.subTest(symbol=symbol, state=state, target_qty=target_qty):
                with tempfile.TemporaryDirectory() as temp_dir:
                    file_path = Path(temp_dir) / "strategy_state.json"

                    save_strategy_state(
                        file_path=file_path,
                        symbol=symbol,
                        state=state,
                        target_qty=target_qty
                    )

                    with open(file_path, "r") as file:
                        actual = json.load(file)

                    expected = {
                        "symbol": expected_symbol,
                        "state": state,
                        "target_qty": target_qty
                    }

                    self.assertEqual(actual, expected)

    def test_save_strategy_state_in_valid(self):

        test_cases = [
            ("", "INVESTED", 19),
            ("    ", "INVESTED", 0),
            (19, "OUT", 0),
            (" SPY ", "INVALID", 19),
            ("SPY", "INVESTED", -19),
            ("SPY", "INVESTED", True),
            ("SPY", "OUT", 19),
            ("SPY", "INVESTED", 19.5)
        ]

        for symbol, state, target_qty in test_cases:
            with self.subTest(symbol=symbol, state=state, target_qty=target_qty):
                with tempfile.TemporaryDirectory() as temp_dir:
                    file_path = Path(temp_dir) / "strategy_state.json"

                    with self.assertRaises(ValueError):
                        save_strategy_state(
                            file_path=file_path,
                            symbol=symbol,
                            state=state,
                            target_qty=target_qty
                        )
                    self.assertFalse(file_path.exists())

    def test_overwrite_exsisting_state(self):

        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "strategy_state.json"

            save_strategy_state(
                file_path=file_path,
                symbol="SPY",
                state="INVESTED",
                target_qty=19
            )

            save_strategy_state(
                file_path=file_path,
                symbol="SPY",
                state="OUT",
                target_qty=0
            )

            with open(file_path, "r") as file:
                actual = json.load(file)

                expected = {
                    "symbol": "SPY",
                    "state": "OUT",
                    "target_qty": 0
                }

            self.assertEqual(actual, expected)

    def test_overwrite_exsisting_state_with_invalid(self):

        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "strategy_state.json"

            save_strategy_state(
                file_path=file_path,
                symbol="SPY",
                state="INVESTED",
                target_qty=19
            )

            with self.assertRaises(ValueError):
                save_strategy_state(
                    file_path=file_path,
                    symbol="SPY",
                    state="INVALID",
                    target_qty=0
                )

            with open(file_path, "r") as file:
                actual = json.load(file)

                expected = {
                    "symbol": "SPY",
                    "state": "INVESTED",
                    "target_qty": 19
                }

            self.assertEqual(actual, expected)

    def test_file_exception_propagates(self):

        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "missing_directory" / "strategy_state.json"

            with self.assertRaises(FileNotFoundError):
                save_strategy_state(
                    file_path=file_path,
                    symbol="SPY",
                    state="INVESTED",
                    target_qty=19
                )

