from fastapi import *
from DTO import *
from gigachat import GigaChat
from copy import deepcopy
from calculation import calculation
from repository import *
from retriever import *
import json
import time

app = FastAPI()
giga = GigaChat(
    credentials = "MDFhMjAyZDYtODE0Mi03NjZjLWIzNDAtOWVjZTM4MjY5NTc2OmI2MDQ2N2I3LTc0YWEtNGUxMC04NTJkLWY5YTI1ZjE2MDQ3Mw==", # Заменить ключ авторизации
    verify_ssl_certs = False
)

@app.post("/answer", response_model=OutputJSON)
def request_to_giga(input: InputJSON):
    data1 = getDataByName(input.company1)
    data2 = getDataByName(input.company2)
    financialMetrics1 = calculation(data1)
    financialMetrics2 = calculation(data2)

    retriever = TextRetriever(["Company_1", "Company_2"])
    retrieval_query = ("кабель розетка лампочки предохранитель названия товаров типы продукции характеристики")
    text1 = retriever.search(query=retrieval_query, company="Company_1", top_k=3)
    text2 = retriever.search(query=retrieval_query, company="Company_2",top_k=3)
    print(f"Информация о компаниях из ретривера: {text1}, {text2}")
    #schema = OutputJSON.model_json_schema()
    schema = build_gigachat_schema(OutputJSON)

    systemPrompt = (f"<role> Ты - аналитик компаний, специализирующийся на сравнении компаний. </role> "
              f"<task> "
              "Проанализируй всю полученную информацию и выполни следующие задачи:"
              #f"1) Сопоставь финансовые показатели компании 1 и компании 2. "
              #f"2) Сопоставь финансовые метрики компании 1 и компании 2. "
              f"3) Сопоставь товары компании 1 и компании 2 по названиям товаров, если в другой компании данный товар отсутствует поставь \"-\". "
              f"4) Для каждого сравнения сформируй отдельную строку результата, указывай конкретные значения показателей или характеристики товаров. "
              f"5) Отсутствующие данные не выдумывай. Пропуски заполни символом \"-\". Несоответствующие позиции символом \"!\" "
              f"6) Определи ограничения анализа, учитывая полноту и доступность исходных данных. "
              f"</task>")

    userPrompt = (f"<task> Проведи сравнение следующих компаний: </task>"
                  f"<context> "
                  #f"Компания 1: {input.company1}, " #{input.companiesData[0]} "
                  #f"Компания 2: {input.company2}, "#{input.companiesData[1]} "
                  f"Исходные данные о первой компании: {data1}, "
                  f"Исходные данные о первой компании: {data2}, "
                  #f"Расчитанные метрики компании 1: {financialMetrics1}, "
                  #f"Расчитанные метрики компании 2: {financialMetrics2}, "
                  f"Дополнительная информация о первой компании: {text1}, "
                  f"Дополнительная информация о второй компании: {text2}"
                  f"</context>")
    body = {
        "model" : "GigaChat-2",
        "messages" : [
            {
                "role" : "system",
                "content" : systemPrompt
            },
            {
                "role" : "user",
                "content" : userPrompt
            }
        ],
        "temperature" : 0.0,
        "functions" : [
            {
                "name" : "financial_and_assortment_analysis",
                "parameters" : schema
            }
        ],
        "function_call": {"name": "financial_and_assortment_analysis"}
    }

    startTime = time.perf_counter()
    response = giga.chat(body)
    endTime = time.perf_counter()

    print(f"Выполнение запроса к LLM заняло: {endTime - startTime}сек")
    print("Cтатистика токенов:", response.usage.model_dump())

    result = response.choices[0].message.function_call.arguments
    structured_res = OutputJSON(**result).model_dump(mode="json")

    saveJSON(structured_res)
    saveCSV(input.model_dump(mode="json"), structured_res)

    return structured_res

def build_gigachat_schema(model) -> dict:
    schema = model.model_json_schema()
    definitions = schema.get("$defs", {})

    def resolve(node):
        if isinstance(node, dict):
            if "$ref" in node:
                ref_name = node["$ref"].split("/")[-1]
                if ref_name not in definitions:
                    raise ValueError(f"Не найден $ref: {ref_name}")

                resolved = deepcopy(definitions[ref_name])

                # Переносим дополнительные поля ссылки
                resolved.update({
                    k: v for k, v in node.items()
                    if k != "$ref"
                })
                return resolve(resolved)

            result = {}
            for key, value in node.items():
                if key in ("$defs", "$schema", "title", "default"):
                    continue

                result[key] = resolve(value)

            return result

        if isinstance(node, list):
            return [resolve(item) for item in node]

        return node
    return resolve(schema)
