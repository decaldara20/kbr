import re
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


SEVERITY_BADGE_MAP = {
    "HIGH": "Perlu Perhatian Segera",
    "MEDIUM": "Perlu Penyesuaian",
    "LOW": "Tips Pemeliharaan",
}


def clean_step_text(step: str) -> str:
    """Menghapus awalan penomoran kaku ('Step 1:', '1.', 'Step 2 (Isolasi):') agar penomoran dikelola rapi oleh UI."""
    cleaned = re.sub(r"^\s*(?:Step\s*\d+\s*(?:\([^)]+\))?\s*[:\-–]\s*|\d+\.\s*)", "", str(step), flags=re.IGNORECASE)
    return cleaned.strip()


def clean_steps_list(steps: List[str]) -> List[str]:
    return [clean_step_text(s) for s in steps if str(s).strip()]


def format_warning(
    code: str,
    severity: str,
    title: str,
    message: str,
) -> Dict[str, Any]:
    sev = severity.upper()
    return {
        "code": code,
        "severity": sev,
        "badge_label": SEVERITY_BADGE_MAP.get(sev, "Informasi"),
        "title": title,
        "message": message.strip(),
    }


class DisplayMetricItem(BaseModel):
    label: str
    value: str
    subtext: Optional[str] = None
    tone: str = "neutral"  # "neutral" | "good" | "warning" | "danger"


class RuleTraceItem(BaseModel):
    rule_id: str = Field(..., description="Identifier aturan SWRL atau hipotesis Backward Chaining")
    inference_type: str = Field(..., description="FORWARD_CHAINING | BACKWARD_CHAINING | PROXY_ABSTRACTION")
    task_domain: str = Field(..., description="Task 1 - Task 5")
    premises_matched: List[str] = Field(default_factory=list, description="Fakta input & observasi awam yang memicu aturan")
    inferred_conclusion: str = Field(..., description="Kesimpulan logis yang diturunkan")
    actionable_directive: str = Field(..., description="Arahan tindakan konkret untuk pengguna pemula")


class KBRConsultResponse(BaseModel):
    task_id: str
    task_name: str
    engine_mode: str
    overall_status: str  # "IDEAL" | "PERLU_PENYESUAIAN" | "BERISIKO_TINGGI" | "TERDIAGNOSA" | "BUTUH_OBSERVASI_LANJUTAN"
    status_label: str
    summary: str
    display_metrics: List[DisplayMetricItem] = Field(default_factory=list)
    computed_metrics: Dict[str, Any] = Field(default_factory=dict)
    warnings: List[Dict[str, Any]] = Field(default_factory=list)
    recommendations: List[Dict[str, Any]] = Field(default_factory=list)
    blocked_items: List[Dict[str, Any]] = Field(default_factory=list)
    follow_up_questions: List[Dict[str, Any]] = Field(default_factory=list)
    reasoning_trace: List[RuleTraceItem] = Field(default_factory=list)


STATUS_LABEL_MAP = {
    "IDEAL": "Konfigurasi Ideal & Aman",
    "PERLU_PENYESUAIAN": "Layak dengan Penyesuaian",
    "BERISIKO_TINGGI": "Berisiko Tinggi — Perlu Revisi",
    "TERDIAGNOSA": "Akar Penyebab Teridentifikasi",
    "BUTUH_OBSERVASI_LANJUTAN": "Membutuhkan Observasi Tambahan",
}


def build_kbr_response(
    task_id: str,
    task_name: str,
    engine_mode: str,
    overall_status: str,
    summary: str,
    display_metrics: Optional[List[Dict[str, Any]]] = None,
    computed_metrics: Optional[Dict[str, Any]] = None,
    warnings: Optional[List[Dict[str, Any]]] = None,
    recommendations: Optional[List[Dict[str, Any]]] = None,
    blocked_items: Optional[List[Dict[str, Any]]] = None,
    follow_up_questions: Optional[List[Dict[str, Any]]] = None,
    reasoning_trace: Optional[List[RuleTraceItem]] = None,
) -> KBRConsultResponse:
    dm_objects = [
        DisplayMetricItem(**m) if isinstance(m, dict) else m
        for m in (display_metrics or [])
    ]
    return KBRConsultResponse(
        task_id=task_id,
        task_name=task_name,
        engine_mode=engine_mode,
        overall_status=overall_status,
        status_label=STATUS_LABEL_MAP.get(overall_status, overall_status.replace("_", " ")),
        summary=summary,
        display_metrics=dm_objects,
        computed_metrics=computed_metrics or {},
        warnings=warnings or [],
        recommendations=recommendations or [],
        blocked_items=blocked_items or [],
        follow_up_questions=follow_up_questions or [],
        reasoning_trace=reasoning_trace or [],
    )
