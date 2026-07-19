from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class Signal(BaseModel):
    signal_id: str
    source_row_id: str
    original_text: str
    problem: str = ""
    affected_user: str = ""
    context: str = ""
    current_workaround: str = ""
    pain_type: str = "unknown"
    urgency_score: float = 0.0
    willingness_to_pay_signal: float = 0.0
    solution_mentioned: bool = False
    location: Optional[str] = None
    confidence: float = 0.0


class ColumnMapping(BaseModel):
    text_column: str
    timestamp_column: Optional[str] = None
    rating_column: Optional[str] = None
    location_column: Optional[str] = None
    category_column: Optional[str] = None
    source_column: Optional[str] = None
    user_id_column: Optional[str] = None


class SchemaDetection(BaseModel):
    columns: List[str]
    detected_mapping: ColumnMapping
    row_count: int
    sample_rows: List[Dict[str, Any]]
    column_stats: Dict[str, Any]


class UploadResponse(BaseModel):
    job_id: str
    filename: str
    schema_detection: SchemaDetection
    message: str


class JobMetadata(BaseModel):
    job_id: str
    original_filename: str
    created_at: str
    status: str = "uploaded"
    row_count: int = 0
    text_column: str = ""
    column_mapping: Optional[ColumnMapping] = None
    demo_mode: bool = True
    stages_completed: List[str] = Field(default_factory=list)
    current_stage: str = ""
    error: Optional[str] = None


class ClusterResult(BaseModel):
    cluster_id: int
    label: str = ""
    keywords: List[str] = Field(default_factory=list)
    size: int = 0
    coherence_score: float = 0.0
    representative_texts: List[str] = Field(default_factory=list)
    signal_ids: List[str] = Field(default_factory=list)


class OpportunityScore(BaseModel):
    total: float = 0.0
    frequency: float = 0.0
    urgency: float = 0.0
    growth_trend: float = 0.0
    evidence_diversity: float = 0.0
    cluster_coherence: float = 0.0
    willingness_to_pay: float = 0.0
    solution_gap: float = 0.0
    geographic_concentration: float = 0.0
    anomaly_emergence: float = 0.0
    explanation: str = ""
    confidence: float = 0.0
    missing_components: List[str] = Field(default_factory=list)


class OpportunityCandidate(BaseModel):
    opportunity_id: str
    title: str = ""
    description: str = ""
    cluster_id: int = -1
    score: OpportunityScore = Field(default_factory=OpportunityScore)
    keywords: List[str] = Field(default_factory=list)
    signal_count: int = 0
    supporting_evidence_count: int = 0
    contradicting_evidence_count: int = 0
    trend: str = "stable"
    verdict: str = "pending"
    agent_verdicts: Dict[str, Any] = Field(default_factory=dict)


class EvidenceItem(BaseModel):
    signal_id: str
    text: str
    similarity_score: float = 0.0
    evidence_type: str = "supporting"  # "supporting" or "contradicting"
    source_row_id: str = ""


class AgentVerdict(BaseModel):
    agent_name: str
    verdict: str = ""
    confidence: float = 0.0
    reasoning: str = ""
    findings: Dict[str, Any] = Field(default_factory=dict)
    limitations: List[str] = Field(default_factory=list)


class RAGRequest(BaseModel):
    job_id: str
    opportunity_id: str = ""
    question: str


class RAGResponse(BaseModel):
    answer: str
    evidence: List[EvidenceItem] = Field(default_factory=list)
    limitations: List[str] = Field(default_factory=list)


class AnalysisRequest(BaseModel):
    text_column: str
    timestamp_column: Optional[str] = None
    rating_column: Optional[str] = None
    location_column: Optional[str] = None
    category_column: Optional[str] = None
    source_column: Optional[str] = None


class AnalysisStatus(BaseModel):
    job_id: str
    status: str
    current_stage: str = ""
    stages_completed: List[str] = Field(default_factory=list)
    progress_percent: float = 0.0
    error: Optional[str] = None


class FinalReport(BaseModel):
    job_id: str
    created_at: str
    total_rows: int = 0
    cleaned_rows: int = 0
    signals_extracted: int = 0
    clusters_found: int = 0
    opportunities_found: int = 0
    top_opportunities: List[OpportunityCandidate] = Field(default_factory=list)
    summary: str = ""
    demo_mode: bool = True
    limitations: List[str] = Field(default_factory=list)
