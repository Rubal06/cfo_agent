# tools/ai_pdf_tool.py
from openai import OpenAI
import os, json

class AITool:
    def __init__(self, api_key):
        self.client = OpenAI(api_key=api_key)

    def run(self, text):
        prompt = f"""
        Extract total Revenue, Expenses, Profit from this text.
        Return JSON: {{ "Revenue": ..., "Expenses": ..., "Profit": ..., "RevenueByCategory": {{}} }}
        Text:
        {text}
        """
        response = self.client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=[{"role":"user","content":prompt}]
)


        try:
            data = json.loads(response.choices[0].message["content"])
        except:
            data = {"Revenue": 0, "Expenses": 0, "Profit": 0, "RevenueByCategory": {}}
        return data
