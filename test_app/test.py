import pymupdf

def extract_data():
    with pymupdf.open("../test_data/pdf/Годовая отчетность ОАО \"ВНИИКП\" 2025.pdf") as doc:
        pages = []

        for index, p in enumerate(doc):
            print(f"Страница: {index+1}")

            page = p.get_textpage_ocr(language="rus+eng", dpi=300, full=True)
            page_text = p.get_text(textpage = page)
            pages.append(page_text)


    text = "\n".join(pages)

    with open("../test_data/data/data1.txt", "w", encoding="utf-8") as output:
        output.write(text)


extract_data()