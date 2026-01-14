import MetaTrader5 as mt5
import os
import json

def load_secrets():
    """Loads account credentials from secrets.json."""
    # construct path relative to this file
    secrets_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config', 'secrets.json')
    try:
        with open(secrets_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: secrets.json not found at {secrets_path}")
        return None
    except json.JSONDecodeError:
        print(f"Error: secrets.json is not valid JSON")
        return None

def connect_mt5(account=None, password=None, server=None):
    """Initializes and logs into the MT5 terminal."""
    if not mt5.initialize():
        print(f"initialize() failed, error code: {mt5.last_error()}")
        return False
    
    # If arguments are provided, use them. Otherwise try to load from secrets.
    if not account or not password or not server:
        secrets = load_secrets()
        if secrets:
            account = secrets.get('account')
            password = secrets.get('password')
            server = secrets.get('server')
            path = secrets.get('path')
    
    # Try to initialize with path if provided, otherwise default
    init_args = {}
    if path:
        init_args['path'] = path
        
    # Attempt to initialize MT5
    if not mt5.initialize(**init_args):
        print(f"initialize() failed, error code: {mt5.last_error()}")
        return False
    
    # If initialization is successful, attempt to log in if credentials are available
    if account and password and server:
        try:
            authorized = mt5.login(int(account), password=password, server=server)
            if authorized:
                print(f"Connected to account #{account}")
                return True
            else:
                print(f"Failed to connect: {mt5.last_error()}")
                return False
        except ValueError:
             print("Error: Account must be an integer.")
             return False
    else:
         print("Warning: No credentials provided in args or secrets.json. Initialized but not logged in.")
         return True

def shutdown_mt5():
    mt5.shutdown()
