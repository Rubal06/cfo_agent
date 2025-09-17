# tools/risk_tool.py
class RiskTool:
    def run(self, metrics: dict):
        alerts = []
        if metrics.get("profit", 0) < 0:
            alerts.append("Warning: Negative profit!")
        if metrics.get("expenses", 0) > metrics.get("revenue", 0) * 0.9:
            alerts.append("High expenses relative to revenue!")
        return {"alerts": alerts}
