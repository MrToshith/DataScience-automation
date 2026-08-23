from typing import Dict, Any
from ..services.report import ReportService
from ..utils.helpers import sanitize_for_json


class ReportAgent:
    """
    Report Generation Agent
    Responsibilities:
    - Integrates end-to-end pipeline results into an executive summary
    - Emphasizes business outcomes, key drivers, and caveats
    - Generates actionable strategic recommendations
    """
    def synthesize(self, run_data: Dict[str, Any]) -> Dict[str, Any]:
        report = ReportService.generate_report(run_data)
        report["agent"] = "Report Generation Agent"
        return sanitize_for_json(report)


report_agent = ReportAgent()
