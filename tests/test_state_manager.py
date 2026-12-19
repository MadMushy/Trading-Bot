import unittest
import tempfile
import json
from pathlib import Path
from unittest.mock import patch
from state_manager import save_strategy_state, validate_strategy_state, load_strategy_state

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
            self.assertEqual(list(Path(temp_dir).iterdir()), [file_path])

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

    def test_load_strategy_state_valid(self):

        test_cases = [
            ("SPY", "INVESTED", 19, "SPY"),
            ("SPY", "INVESTED", 0, "SPY"),
            ("SPY", "OUT", 0, "SPY"),
            (" SPY ", "INVESTED", 19, "SPY")
        ]
        
        #Unpack touple, call subtest, write temp file directory
        for symbol, state, target_qty, expected_symbol in test_cases:
            with self.subTest(symbol=symbol, state=state, target_qty=target_qty):
                with tempfile.TemporaryDirectory() as temp_dir:
                    file_path = Path(temp_dir) / "strategy_state.json"

                    #Construct input dirctionary
                    input_dict = {
                        "symbol": symbol,
                        "state": state,
                        "target_qty": target_qty
                    }
                    
                    #Write json to temp directiory
                    with open(file_path, "w") as file:
                        json.dump(input_dict, file)

                    #call the Json just written
                    actual = load_strategy_state(file_path)
                    
                    #Show what the dict returned from the function should look like
                    expected = {
                        "symbol": expected_symbol,
                        "state": state,
                        "target_qty": target_qty
                    }

                    #Compare what we got vs what we should get
                    self.assertEqual(actual, expected)

    def test_load_strategy_state_in_valid(self):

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

                    #Construct input dirctionary
                    input_dict = {
                        "symbol": symbol,
                        "state": state,
                        "target_qty": target_qty
                    }
                    
                    #Write json to temp directiory
                    with open(file_path, "w") as file:
                        json.dump(input_dict, file)

                    with self.assertRaises(ValueError):
                        load_strategy_state(file_path)

    def test_load_invalid_data_type(self):

        test_cases = [
            ["SPY", "INVESTED", 19],
            None,
            "SPY",
            19,
            True
        ]

        for input_data in test_cases:
            with self.subTest(input_data=input_data):
                with tempfile.TemporaryDirectory() as temp_dir:
                    file_path = Path(temp_dir) / "strategy_state.json"

                    with open(file_path, "w", encoding="utf-8") as file:
                        json.dump(input_data, file)

                    with self.assertRaises(ValueError):
                        load_strategy_state(file_path)

    def test_load_missing_keys(self):

        test_cases = [
            {"state": "INVESTED", "target_qty": 19},
            {"symbol": "SPY", "target_qty": 19},
            {"symbol": "SPY", "state": "INVESTED"},
            {}
        ]

        for input_data in test_cases:
            with self.subTest(input_data=input_data):
                with tempfile.TemporaryDirectory() as temp_dir:
                    file_path = Path(temp_dir) / "strategy_state.json"

                    with open(file_path, "w", encoding="utf-8") as file:
                        json.dump(input_data, file)

                    with self.assertRaises(ValueError):
                        load_strategy_state(file_path)
 
    def test_load_missing_files(self):

        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "strategy_state.json"

            with self.assertRaises(FileNotFoundError):
                load_strategy_state(file_path)

    def test_load_corrupted_files(self):

        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "strategy_state.json"

            with open(file_path, "w", encoding="utf-8") as file:
                file.write('{"symbol": "SPY", "state":')

            with self.assertRaises(json.JSONDecodeError):
                load_strategy_state(file_path)

    def test_atomic_save_write_failure(self):

        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "strategy_state.json"

            save_strategy_state(
                file_path=file_path,
                symbol="SPY",
                state="INVESTED",
                target_qty=19
            )

            #capture original data in json for comparison after simulated crash
            original_data = file_path.read_bytes()
            
            #Helper function to simulate OS error
            def failing_dump(data, file, **kwargs):
                file.write('{"symbol":')
                raise OSError("Simulated write failire")
            
            #Mock side effect for raising our OS error
            with patch("state_manager.json.dump") as mock_dump:
                mock_dump.side_effect = failing_dump
                
                #Attempts to update same Json but this will trigger the side effect instead
                with self.assertRaises(OSError):
                    save_strategy_state(
                        file_path=file_path,
                        symbol="SPY",
                        state="OUT",
                        target_qty=0
                )

            directory = Path(temp_dir)
            actual_files = list(directory.iterdir())
            expected_files = [file_path]

            #verify orifinal Json file was not changed
            self.assertEqual(file_path.read_bytes(), original_data)
            #Verify temp file was deleated
            self.assertEqual(actual_files, expected_files)

    def test_atomic_save_fsync_failure(self):

        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "strategy_state.json"

            save_strategy_state(
                file_path=file_path,
                symbol="SPY",
                state="INVESTED",
                target_qty=19
            )

            #capture original data in json for comparison after simulated crash
            original_data = file_path.read_bytes()

            #Mock side effect for raising our OS error
            with patch("state_manager.os.fsync") as mock_fsync:
                mock_fsync.side_effect = OSError("Simulated synchronization failure")
                
                #Attempts to update same Json but this will trigger the side effect instead
                with self.assertRaises(OSError):
                    save_strategy_state(
                        file_path=file_path,
                        symbol="SPY",
                        state="OUT",
                        target_qty=0
                )

            directory = Path(temp_dir)
            actual_files = list(directory.iterdir())
            expected_files = [file_path]
            
            mock_fsync.assert_called_once()
            #verify orifinal Json file was not changed
            self.assertEqual(file_path.read_bytes(), original_data)
            #Verify temp file was deleated
            self.assertEqual(actual_files, expected_files)

    def test_atomic_save_replace_failure(self):

        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "strategy_state.json"

            save_strategy_state(
                file_path=file_path,
                symbol="SPY",
                state="INVESTED",
                target_qty=19
            )

            #capture original data in json for comparison after simulated crash
            original_data = file_path.read_bytes()

            #Mock side effect for raising our OS error
            with patch("state_manager.os.replace") as mock_replace:
                mock_replace.side_effect = OSError("Simulated replacement failure")
                
                #Attempts to update same Json but this will trigger the side effect instead
                with self.assertRaises(OSError):
                    save_strategy_state(
                        file_path=file_path,
                        symbol="SPY",
                        state="OUT",
                        target_qty=0
                )

            directory = Path(temp_dir)
            actual_files = list(directory.iterdir())
            expected_files = [file_path]
            
            mock_replace.assert_called_once()
            #verify orifinal Json file was not changed
            self.assertEqual(file_path.read_bytes(), original_data)
            #Verify temp file was deleated
            self.assertEqual(actual_files, expected_files)

    def test_atomic_save_creation_failure(self):

        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "strategy_state.json"

            save_strategy_state(
                file_path=file_path,
                symbol="SPY",
                state="INVESTED",
                target_qty=19
            )

            #capture original data in json for comparison after simulated crash
            original_data = file_path.read_bytes()

            #Mock side effect for raising our OS error
            with patch("state_manager.tempfile.NamedTemporaryFile") as mock_temp_file:
                mock_temp_file.side_effect = OSError("Simulated creation failure")
                
                #Attempts to update same Json but this will trigger the side effect instead
                with self.assertRaisesRegex(OSError, "Simulated creation failure"):
                    save_strategy_state(
                        file_path=file_path,
                        symbol="SPY",
                        state="OUT",
                        target_qty=0
                )

            directory = Path(temp_dir)
            actual_files = list(directory.iterdir())
            expected_files = [file_path]
            
            
            mock_temp_file.assert_called_once()
            #verify orifinal Json file was not changed
            self.assertEqual(file_path.read_bytes(), original_data
            self.assertEqual(actual_files, expected_files)
