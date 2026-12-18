import csv
import json
import pymupdf
from typing import Any

def getDataFromTXT(path: str)-> str:
    with open(path, "r", encoding="utf-8") as file:
        text = file.read()
        return text


def getDataFromJSON(path: str)-> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as file:
        dataJSON = json.load(file)
        return dataJSON


def getDataFromPDF(path:str)->str:
    with pymupdf.open(path) as file:
        pages = []

        for index, p in enumerate(file):
            print(f"Страница: {index+1}")

            page = p.get_textpage_ocr(language="rus+eng", dpi=300, full=True)
            page_text = p.get_text(textpage = page)
            pages.append(page_text)

    text = "\n".join(pages)

    with open("test_data/data/data1.txt", "w", encoding="utf-8") as output:
        output.write(text)

    return text


def saveJSON(result):
    with open("results/result.json", "w", encoding="utf-8") as file:
        json.dump(result, file, indent=2, ensure_ascii=False)


def saveCSV(request_data, result):
    fields = ["Запрос", "Результат"]

    with open("results/result.csv", "a", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerow({"Запрос": json.dumps(request_data, ensure_ascii=False),
            "Результат": json.dumps(result, ensure_ascii=False)})

def getDataByName(name:str):
    companies = {
        "ОАО ВНИИКП1" : "Company_1",
        "ОАО ВНИИКП2" : "Company_2"
    }

    if name not in companies:
        raise ValueError(f"Информация по компании {name} не найдена")
    else:
        return getDataFromJSON(f"test_data/data/{companies[name]}/data.json")