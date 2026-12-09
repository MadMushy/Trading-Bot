import json

def save_strategy_state(file_path, symbol, state, target_qty):
    #Validation tests
    if not isinstance(symbol, str) or not symbol.strip():
        raise ValueError("Symbol must be a nonempty string.")
    if state not in ("INVESTED", "OUT"):
        raise ValueError("Not in proper state.")
    if type(target_qty) is not int or target_qty < 0:
        raise ValueError("Target needs to be nonnegative and an integer.")
    if state == "OUT" and target_qty > 0:
        raise ValueError("Target quantity cannot be above zero when state is OUT")
    
    #Create data to store in json
    data = {
        "symbol": symbol.strip(),
        "state": state,
        "target_qty": target_qty
    }

    #Write file to json
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)
