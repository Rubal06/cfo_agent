# tools/pdf_tool.py
import pdfplumber
import re
import pandas as pd

class PDFTool:
    def run(self, file_path: str):
        revenue = 0
        expenses = 0
        text_all = ""
        tables_all = []

        # Open PDF
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                # Extract text
                text = page.extract_text() or ""
                text_all += text + "\n"

                # Extract tables
                tables = page.extract_tables()
                for table in tables:
                    df = pd.DataFrame(table[1:], columns=table[0])
                    tables_all.append(df)

                    # Try to sum revenue/expenses if columns exist
                    if "Revenue" in df.columns:
                        revenue += pd.to_numeric(df["Revenue"], errors='coerce').sum(skipna=True)
                    if "Expenses" in df.columns:
                        expenses += pd.to_numeric(df["Expenses"], errors='coerce').sum(skipna=True)

        # Fallback: regex search in text if table extraction failed
        if revenue == 0:
            matches = re.findall(r"Revenue[:\s]\s*([\d,]+)", text_all, re.IGNORECASE)
            for m in matches:
                revenue += float(m.replace(",", ""))
        if expenses == 0:
            matches = re.findall(r"Expenses[:\s]\s*([\d,]+)", text_all, re.IGNORECASE)
            for m in matches:
                expenses += float(m.replace(",", ""))

        profit = revenue - expenses
        return {
            "revenue": revenue,
            "expenses": expenses,
            "profit": profit,
            "tables_found": len(tables_all),
            "text_preview": text_all[:500]  # first 500 chars
        }
