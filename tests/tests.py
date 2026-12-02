import json

with open("../paragraf-cases.json", encoding="utf-8") as file:
    cases = json.load(file)

print(cases[0]['id'])