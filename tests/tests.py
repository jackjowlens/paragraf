import csv
import json
import pandas as pd
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


HERE = Path(__file__).resolve().parent
CASES_PATH = HERE / "paragraf-cases.json"
OUTPUT_PATH = HERE / "paragraf-results.csv"
API_URL = "http://127.0.0.1:8000/api/v1/clause"
LIMIT = 2


def load_cases(path):
    with path.open(encoding="utf-8-sig") as file:
        return json.load(file)


def call_api(url, request_data):
    request_body = json.dumps(request_data, ensure_ascii=False).encode("utf-8")
    request = Request(
        url,
        data=request_body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=60) as response:
            status, body = response.status, response.read()
    except HTTPError as error:
        with error:
            status, body = error.code, error.read()

    text = body.decode("utf-8", errors="replace")
    try:
        result = json.loads(text)
    except json.JSONDecodeError:
        result = text
    return {"http_status": status, "body": result}


def write_results(path, rows):
    table = pd.DataFrame(
        [
            {
                "запрос": json.dumps(request, ensure_ascii=False),
                "результат": json.dumps(result, ensure_ascii=False),
            }
            for request, result in rows
        ]
    )
    table.to_csv(path, index=False, sep=";", encoding="utf-8-sig")


def main():
    cases = load_cases(CASES_PATH)
    if LIMIT is not None:
        cases = cases[:LIMIT]
    rows = []
    for case in cases:
        request_data = case["request"].copy()
        request_data["clause_str"] = request_data.pop("clause_text")
        try:
            result = call_api(API_URL, request_data)
        except (URLError, TimeoutError) as error:
            raise SystemExit(
                f"Не удалось выполнить {case['id']}. Проверь адрес и запуск API: {error}"
            ) from error
        rows.append((request_data, result))

    write_results(OUTPUT_PATH, rows)
    print(f"Записано строк: {len(rows)}. Файл: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
