import json
import os

def json_open(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
    
def cli() -> None:
    if os.name == "nt":os.system('cls')
    else:os.system('clear')