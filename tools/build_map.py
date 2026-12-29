import json

map_data = {
    "name": "داد نقشه",
    "countries": [],
    "provinces": []
}

with open("static/map.json", "w", encoding="utf-8") as file:
    json.dump(map_data, file, ensure_ascii=False, indent=2)
