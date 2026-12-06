from fastapi import *
from pydantic import BaseModel
from gigachat import GigaChat
import json
import csv
import time
import calculation

app = FastAPI()

class Element(BaseModel):
    line_code: str
    source: str
    values: dict[str, int | None]

class FinancialData(BaseModel):
    revenue: Element
    net_profit: Element
    total_assets: Element
    equity: Element
    long_term_liabilities: Element
    short_term_liabilities: Element
    accounts_payable: Element
    cash: Element
    current_assets: Element

class InputJSON(BaseModel):
    company_name: str
    reporting_year: int
    currency: str
    unit: str
    financial_indicators: FinancialData

class OutputJSON(BaseModel):
    company_name: str
    reporting_year: int
    calculated_metrics: dict[str, float | None]
    financial_analysis: str
    identify_risks: list[str]
    limitations: list[str]
    conclusion: str

class OutputGiga(BaseModel):
    financial_analysis: str
    identify_risks: list[str]
    limitations: list[str]
    conclusion: str

giga = GigaChat(
    credentials = "", # Заменить ключ авторизации
    verify_ssl_certs = False
)

@app.post("/answer", response_model=OutputJSON)
def request_to_giga(input: InputJSON):
    metrics = calculation.calculation(input)
    financial_data = input.model_dump_json(indent=2)
    prompt = (f"<role> Ты - опытный сотрудник банка. </role> "
              #f"<task> Нужно определить кредитоспособность компании ОАО ВНИИКП. Произведи оценку её финансового положения путём оценки бухгалтерской информации и вычисления метрик, а так же оценкой возможных рисков </task>"
              f"<task> 1) Проанализируй исходные финансовые показатели компании. "
              f"2) Интерпретируй переданные финансовые метрики, оценивая ликвидность, рентабельность и финансовую устойчивость."
              f"3) На основании проведённого анализа выяви потенциальные риски для кредитоспособности компании."
              f"4) Определи ограничения анализа, учитывая полноту и доступность исходных данных."
              f"5) Сформируй итоговое заключение о финансовом состоянии и кредитоспособности компании, опираясь на результаты предыдущих этапов. </task>"
              f"<context> Исходные данные компании: {financial_data}, расчитанные метрики: {metrics} </context>")

    body = {
        "model" : "GigaChat-2",
        "messages" : [
            {
                "role" : "user",
                "content" : prompt
            },
        ],
        "temperature" : 0.0,
        "functions" : [
            {
                "name" : "financial_analysis",
                "parameters" : OutputGiga.model_json_schema()
            }
        ],
        "function_call": {"name": "financial_analysis"}
    }

    start_time = time.perf_counter()
    response = giga.chat(body)
    end_time = time.perf_counter()
    print("Длина промпта:", len(prompt), "символов")
    print(f"Выполнение запроса к LLM заняло: {end_time - start_time}сек")
    print(f"Использовано {response.usage.prompt_tokens} входных токенов")
    print(f"Использовано {response.usage.completion_tokens} выходных токенов")

    result = response.choices[0].message.function_call.arguments

    analysis = OutputGiga(**result)

    final_result = OutputJSON(
        company_name = input.company_name,
        reporting_year = input.reporting_year,
        calculated_metrics = metrics,
        financial_analysis = analysis.financial_analysis,
        identify_risks = analysis.identify_risks,
        limitations = analysis.limitations,
        conclusion = analysis.conclusion)

    result_data = final_result.model_dump(mode="json")
    print("Полная статистика:", response.usage.model_dump())
    save_json(result_data)
    save_csv(input.model_dump(mode="json"), result_data)

    return final_result

def save_json(result):
    with open("results/result.json", "w", encoding="utf-8") as file:
        json.dump(result, file, indent=2, ensure_ascii=False)

def save_csv(request_data, result):
    fields = ["Запрос", "Результат"]

    with open("results/result.csv", "a", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerow({"Запрос": json.dumps(request_data, ensure_ascii=False),
            "Результат": json.dumps(result, ensure_ascii=False)})
