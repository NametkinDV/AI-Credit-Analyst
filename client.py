import json
import httpx

def send_company_data():
    with open("test_data/data/data1.json", "r", encoding="utf-8") as file:
        company_data = json.load(file)
    response = httpx.post("http://127.0.0.1:8000/answer", json=company_data, timeout=120)
    response.raise_for_status()

    result = response.json()
    print(json.dumps(result, indent=2, ensure_ascii=False))

send_company_data()
