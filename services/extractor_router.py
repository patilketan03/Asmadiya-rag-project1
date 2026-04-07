from extractors.pdf_extractor import extract_pdf
from extractors.docx_extractor import extract_docx
from extractors.txt_extractor import extract_txt
from extractors.excel_extractor import extract_excel
from extractors.csv_extractor import extract_csv


def extract_text(file):
    filename = file.name.lower()

    if filename.endswith(".pdf"):
        return extract_pdf(file)

    elif filename.endswith(".docx"):
        return extract_docx(file)

    elif filename.endswith(".txt"):
        return extract_txt(file)

    elif filename.endswith((".xlsx", ".xls")):
        return extract_excel(file)

    else:
        return "Unsupported file type"