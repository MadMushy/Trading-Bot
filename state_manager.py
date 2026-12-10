import json

def save_strategy_state(file_path, symbol, state, target_qty):
    #Validation tests
    validate_strategy_state(symbol, state, target_qty)
    
    #Create data to store in json
    data = {
        "symbol": symbol.strip(),
        "state": state,
        "target_qty": target_qty
    }

    #Write file to json
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

def load_strategy_state(file_path):

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    #Validate file has required componets
    if not isinstance(data, dict):
        raise ValueError("File needs to be a dictionary.")
    required_keys = {"symbol", "state", "target_qty"}
    if not required_keys.issubset(data):
        raise ValueError("Missing or incomplete data.")
    
    #Validate strategy state
    validate_strategy_state(
        symbol=data["symbol"],
        state=data["state"],
        target_qty=data["target_qty"]
    )

    #Normalize symbol
    data["symbol"] = data["symbol"].strip()

    return data

def validate_strategy_state(symbol, state, target_qty):

    if not isinstance(symbol, str) or not symbol.strip():
        raise ValueError("Symbol must be a nonempty string.")
    if state not in ("INVESTED", "OUT"):
        raise ValueError("Not in proper state.")
    if type(target_qty) is not int or target_qty < 0:
        raise ValueError("Target needs to be nonnegative and an integer.")
    if state == "OUT" and target_qty > 0:
        raise ValueError("Target quantity cannot be above zero when state is OUT")

    return None
