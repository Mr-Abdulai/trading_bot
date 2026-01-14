from enum import Enum

class BotState(Enum):
    SCANNING = "SCANNING"
    IN_TRADE = "IN_TRADE"
    COOLING_DOWN = "COOLING_DOWN"
    ERROR = "ERROR"
