from typing import Any, Dict, List, Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from forward_engine import AquariumForwardEngine
from backward_engine import AquariumBackwardDiagnosticEngine
from trace_formatter import KBRConsultResponse, build_kbr_response

app = FastAPI(
    title="Sistem Pakar Akuarium Air Tawar (KBR v3 - Team 7)",
    description=(
        "Mesin Penalaran Berbasis Pengetahuan Hibrida v3: Dual-Horizon Growth Stage, "
        "Validasi Footprint Ekologis (FishBase & Seriously Fish), Pellet SWRL, & Backward Chaining."
    ),
    version="3.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

forward_engine = AquariumForwardEngine()
backward_engine = AquariumBackwardDiagnosticEngine(forward_engine)


class InhabitantItem(BaseModel):
    species_id: str = Field(..., example="Channa_marulioides")
    count: int = Field(default=1, ge=1, example=1)
    growth_stage: str = Field(
        default="dewasa",
        pattern="^(baby|remaja|dewasa)$",
        description="Fase ukuran ikan saat ini: 'baby', 'remaja', atau 'dewasa'",
        example="baby",
    )


class Task1EcosystemRequest(BaseModel):
    inhabitants: List[InhabitantItem] = Field(..., min_length=1)
    panjang_cm: float = Field(..., gt=0, example=60.0)
    lebar_cm: float = Field(..., gt=0, example=30.0)
    tinggi_cm: float = Field(..., gt=0, example=35.0)
    filter_id: str = Field(default="Filter_Hang_On_Back_HOB", example="Filter_Hang_On_Back_HOB")
    hardscape_ids: List[str] = Field(default_factory=list, example=["Kayu_Rasamala_Driftwood"])
    water_source_id: str = Field(default="Air_PDAM_Endapan", example="Air_PDAM_Endapan")
    room_condition_id: str = Field(default="Ruang_Biasa_Sejuk", example="Ruang_Biasa_Sejuk")
    lighting_id: str = Field(default="Lampu_LED_Medium_24W", example="Lampu_LED_Medium_24W")
    co2_id: str = Field(default="Setup_Tanpa_CO2", example="Setup_Tanpa_CO2")
    light_hours_per_day: int = Field(default=8, ge=0, le=24, example=8)
    has_live_plants_or_shelter: bool = Field(default=True, example=True)


class Task2AcclimationRequest(BaseModel):
    species_ids: List[str] = Field(..., min_length=1, example=["Neocaridina_davidi", "Poecilia_reticulata"])
    long_travel_time: bool = Field(default=False)
    room_condition_id: str = Field(default="Ruang_Biasa_Sejuk", example="Ruang_Biasa_Sejuk")


class Task3FeedingRequest(BaseModel):
    species_ids: List[str] = Field(..., min_length=1, example=["Paracheirodon_innesi", "Corydoras_panda"])
    fish_growth_stage: str = Field(default="dewasa", pattern="^(bibit|dewasa)$", example="dewasa")
    care_goal: str = Field(default="harian", pattern="^(harian|pertumbuhan|warna)$", example="harian")


class Task4TroubleshootingRequest(BaseModel):
    primary_complaint_id: str = Field(..., example="Gejala_Tidak_Nafsu_Makan")
    target_species_id: Optional[str] = Field(default=None, example="Poecilia_reticulata")
    tankmate_species_ids: List[str] = Field(default_factory=list, example=[])
    water_source_id: Optional[str] = Field(default=None, example="Air_PDAM_Endapan")
    room_condition_id: Optional[str] = Field(default=None, example="Ruang_Ber_AC")
    has_heater: Optional[bool] = Field(default=None, example=False)
    water_observations: Optional[List[str]] = Field(default=None, example=["Tangki_Baru_Kurang_14_Hari", "Air_Berkabut_Putih"])
    is_chased_by_other_fish: Optional[bool] = Field(default=None, example=False)
    visual_disease_symptoms: List[str] = Field(default_factory=list, example=[])


class Task5TreatmentRequest(BaseModel):
    sick_species_id: str = Field(..., example="Poecilia_reticulata")
    visual_symptom_ids: List[str] = Field(..., min_length=1, example=["Gejala_Bintik_Putih_Garam"])
    tankmate_species_ids: List[str] = Field(default_factory=list, example=["Neocaridina_davidi"])
    has_invertebrates_manual_flag: bool = Field(default=False)


@app.get("/")
def root() -> Dict[str, Any]:
    return {
        "system": "Sistem Pakar Akuarium Air Tawar (KBR v3 - Team 7)",
        "version": "3.0.0",
        "owlready2_pellet_ready": forward_engine.pellet_ready,
        "total_species_kb": len(forward_engine.species_map),
        "endpoints": [
            "GET /api/kbr/catalog",
            "POST /api/kbr/task-1",
            "POST /api/kbr/task-2",
            "POST /api/kbr/task-3",
            "POST /api/kbr/task-4",
            "POST /api/kbr/task-5",
        ],
    }


@app.get("/api/kbr/catalog")
def get_kbr_catalog() -> Dict[str, Any]:
    species_list = [
        {
            "species_id": sp["Species_Individual"],
            "common_name_id": sp["Common_Name_ID"],
            "order": sp["Order_Class"],
            "family": sp["Family_Class"],
            "diet_type": sp["dietType"],
            "temperament": sp["temperament"],
            "swimming_zone": sp["swimmingZone"],
            "osmotic_sensitivity": sp["osmoticSensitivity"],
            "size_baby_cm": float(sp["size_baby_cm"]),
            "size_juvenile_cm": float(sp["size_juvenile_cm"]),
            "max_size_cm": float(sp["maxSize_cm"]),
            "min_tank_baby_l": float(sp["minTank_baby_L"]),
            "min_tank_juvenile_l": float(sp["minTank_juvenile_L"]),
            "min_tank_size_l": float(sp["minTankSize_L"]),
            "min_length_baby_cm": float(sp["minLength_baby_cm"]),
            "min_length_juvenile_cm": float(sp["minLength_juvenile_cm"]),
            "min_length_adult_cm": float(sp["minLength_adult_cm"]),
            "copper_sensitive": bool(sp["copperSensitivity"]),
            "bioload_score": int(sp["bioloadScore"]),
            "schooling_min": int(sp["schoolingMin"]),
        }
        for sp in forward_engine.species_map.values()
    ]

    return {
        "species": species_list,
        "filters": [
            {"id": k, "label": v[1], "filtration_power": v[0]}
            for k, v in forward_engine.FILTER_POWER_MAP.items()
        ],
        "hardscapes": [
            {"id": k, "label": v[1], "ph_shift": v[0]}
            for k, v in forward_engine.HARDSCAPE_SHIFT_MAP.items()
        ],
        "lighting": [
            {"id": k, "label": v[1]}
            for k, v in forward_engine.LIGHT_CLASS_MAP.items()
        ],
        "co2_systems": [
            {"id": k, "label": v[1]}
            for k, v in forward_engine.CO2_CLASS_MAP.items()
        ],
        "water_sources": forward_engine.ext["water_sources"],
        "room_conditions": forward_engine.ext["room_conditions"],
        "water_observations": forward_engine.ext["water_observations"],
        "task4_complaints": forward_engine.ext["task4_diagnostics"],
        "task5_visual_symptoms": [
            {
                "symptom_id": k,
                "symptom_label": v["symptom_label"],
                "condition_name": v["condition_name"],
                "is_physical_injury": v["is_physical_injury"],
            }
            for k, v in backward_engine.SYMPTOM_TO_CONDITION_KB.items()
        ],
    }


@app.post("/api/kbr/task-1", response_model=KBRConsultResponse)
def consult_task1_ecosystem(req: Task1EcosystemRequest) -> KBRConsultResponse:
    res = forward_engine.evaluate_task1_ecosystem(
        inhabitants=[item.model_dump() for item in req.inhabitants],
        panjang_cm=req.panjang_cm,
        lebar_cm=req.lebar_cm,
        tinggi_cm=req.tinggi_cm,
        filter_id=req.filter_id,
        hardscape_ids=req.hardscape_ids,
        water_source_id=req.water_source_id,
        room_condition_id=req.room_condition_id,
        lighting_id=req.lighting_id,
        co2_id=req.co2_id,
        light_hours_per_day=req.light_hours_per_day,
        has_live_plants_or_shelter=req.has_live_plants_or_shelter,
    )
    return build_kbr_response(
        task_id="TASK_1",
        task_name="Rekomendasi Penyusunan Ekosistem Akuarium Ideal",
        **res,
    )


@app.post("/api/kbr/task-2", response_model=KBRConsultResponse)
def consult_task2_acclimation(req: Task2AcclimationRequest) -> KBRConsultResponse:
    res = forward_engine.evaluate_task2_acclimation(
        species_ids=req.species_ids,
        long_travel_time=req.long_travel_time,
        room_condition_id=req.room_condition_id,
    )
    return build_kbr_response(
        task_id="TASK_2",
        task_name="Rekomendasi & Tata Cara Aklimatisasi Biota",
        **res,
    )


@app.post("/api/kbr/task-3", response_model=KBRConsultResponse)
def consult_task3_feeding(req: Task3FeedingRequest) -> KBRConsultResponse:
    res = forward_engine.evaluate_task3_feeding(
        species_ids=req.species_ids,
        fish_growth_stage=req.fish_growth_stage,
        care_goal=req.care_goal,
    )
    return build_kbr_response(
        task_id="TASK_3",
        task_name="Rekomendasi Pakan untuk Kesehatan & Pertumbuhan",
        **res,
    )


@app.post("/api/kbr/task-4", response_model=KBRConsultResponse)
def consult_task4_troubleshooting(req: Task4TroubleshootingRequest) -> KBRConsultResponse:
    res = backward_engine.diagnose_task4_troubleshooting(
        primary_complaint_id=req.primary_complaint_id,
        target_species_id=req.target_species_id,
        tankmate_species_ids=req.tankmate_species_ids,
        water_source_id=req.water_source_id,
        room_condition_id=req.room_condition_id,
        has_heater=req.has_heater,
        water_observations=req.water_observations,
        is_chased_by_other_fish=req.is_chased_by_other_fish,
        visual_disease_symptoms=req.visual_disease_symptoms,
    )
    return build_kbr_response(
        task_id="TASK_4",
        task_name="Diagnosa Kendala Akuarium & Langkah Mitigasi",
        **res,
    )


@app.post("/api/kbr/task-5", response_model=KBRConsultResponse)
def consult_task5_treatment(req: Task5TreatmentRequest) -> KBRConsultResponse:
    res = backward_engine.diagnose_and_treat_task5(
        sick_species_id=req.sick_species_id,
        visual_symptom_ids=req.visual_symptom_ids,
        tankmate_species_ids=req.tankmate_species_ids,
        has_invertebrates_manual_flag=req.has_invertebrates_manual_flag,
    )
    return build_kbr_response(
        task_id="TASK_5",
        task_name="Alur Pengobatan Luka Fisik atau Indikasi Penyakit",
        **res,
    )
