# agents/cfo_agent.py
import re
from tools.excel_tool import ExcelTool
from tools.pdf_tool import PDFTool
from tools.risk_tool import RiskTool
from tools.hf_pdf_tool import HFPDFTool  # <-- free alternative

excel_tool = ExcelTool()
pdf_tool = PDFTool()
risk_tool = RiskTool()
hf_tool = HFPDFTool()  # initialize Hugging Face summarizer

def analyze_excel(file_path: str):
    """
    Analyze Excel: sum Revenue, Expenses, Profit, prepare charts
    """
    df = pd.read_excel(file_path)

    # Sum relevant columns
    # Assuming your Excel has 'Sales' as Revenue, 'COGS' as Expenses, 'Profit' as Profit
    revenue = df["Sales"].sum() if "Sales" in df.columns else 0
    expenses = df["COGS"].sum() if "COGS" in df.columns else 0
    profit = df["Profit"].sum() if "Profit" in df.columns else 0

    # Revenue by Category (Segment, Product, or any column)
    revenue_by_category = {}
    if "Product" in df.columns:
        for product, group in df.groupby("Product"):
            revenue_by_category[product] = group["Sales"].sum()

    metrics = {
        "Revenue": revenue,
        "Expenses": expenses,
        "Profit": profit,
        "RevenueByCategory": revenue_by_category
    }

    # Alerts
    alerts = []
    if profit < 0:
        alerts.append("Profit is negative!")

    return {"metrics": metrics, "alerts": alerts}

def analyze_pdf(file_path: str):
    """
    Analyze PDF and extract financial metrics, alerts, and summary.
    """
    # 1️⃣ Extract text and tables
    pdf_result = pdf_tool.run(file_path)
    text = pdf_result.get("text_preview", "")
    
    # 2️⃣ Extract Revenue, Expenses, Profit using regex
    metrics = {}
    
    def extract_number(pattern, group_index=1):
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            num_str = match.group(group_index).replace(",", "")
            try:
                return float(num_str)
            except ValueError:
                return 0
        return 0
    
    metrics["Revenue"] = extract_number(r"revenue.*?\$?([\d,]+\.?\d*)")
    metrics["Expenses"] = extract_number(r"expenses.*?\$?([\d,]+\.?\d*)")
    metrics["Profit"] = extract_number(r"(profit|net income).*?\$?([\d,]+\.?\d*)", group_index=2)
    
    # 3️⃣ Revenue by Category (dummy split)
    revenue_by_category = {}
    tables = pdf_result.get("tables_found", [])
    if not isinstance(tables, list):
        tables = []
    
    if tables:
        for table in tables:
            # Placeholder logic; replace with actual parsing
            for cat in ["Category1", "Category2", "Category3"]:
                revenue_by_category[cat] = metrics["Revenue"] / 3
    metrics["RevenueByCategory"] = revenue_by_category
    
    # 4️⃣ Generate alerts
    alerts = []
    if metrics["Profit"] < 0:
        alerts.append("Profit is negative!")
    if metrics["Revenue"] == 0:
        alerts.append("Revenue could not be extracted.")
    
    # 5️⃣ Hugging Face AI Summary
    ai_summary = hf_tool.run(text)
    
    return {
        "metrics": metrics,
        "alerts": alerts,
        "text_preview": text,
        "ai_summary": ai_summary,
        "tables_found": tables  # always a list
    }
