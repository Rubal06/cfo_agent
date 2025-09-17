# tools/excel_tool.py
import pandas as pd

class ExcelTool:
    def run(self, file_path: str):
        df = pd.read_excel(file_path)
        revenue = df['Revenue'].sum() if 'Revenue' in df.columns else 0
        expenses = df['Expenses'].sum() if 'Expenses' in df.columns else 0
        return {
            "revenue": revenue,
            "expenses": expenses,
            "profit": revenue - expenses
        }
