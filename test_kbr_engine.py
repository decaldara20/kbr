from forward_engine import AquariumForwardEngine
from backward_engine import AquariumBackwardDiagnosticEngine


def run_v3_tests():
    fe = AquariumForwardEngine()
    be = AquariumBackwardDiagnosticEngine(fe)

    print("=== TEST 1A: BABY CHANNA MARU DI TANGKI 60x30x35 (63L) -> DUAL-HORIZON ===")
    t1_baby = fe.evaluate_task1_ecosystem(
        inhabitants=[{"species_id": "Channa_marulioides", "count": 1, "growth_stage": "baby"}],
        panjang_cm=60, lebar_cm=30, tinggi_cm=35,
        filter_id="Filter_Hang_On_Back_HOB",
        hardscape_ids=["Kayu_Rasamala_Driftwood"],
        water_source_id="Air_PDAM_Endapan",
        room_condition_id="Ruang_Biasa_Sejuk",
        lighting_id="Lampu_LED_Low_10W",
        co2_id="Setup_Tanpa_CO2",
    )
    print("Status:", t1_baby["overall_status"])
    print("Warnings:", [(w["severity"], w["title"]) for w in t1_baby["warnings"]])
    assert t1_baby["overall_status"] == "PERLU_PENYESUAIAN", "Baby Channa Maru in 63L should be PERLU_PENYESUAIAN (grow-out OK + future upgrade)!"
    assert any(w["code"] == "Alert_Future_Tank_Upgrade" for w in t1_baby["warnings"])
    assert not any(w["code"] == "Alert_Undersized_Tank" for w in t1_baby["warnings"])

    print("\n=== TEST 1B: TANGKI MENARA SEMPIT (30x30x70 = 63L) UNTUK CHANNA REMAJA -> FOOTPRINT CHECK ===")
    t1_narrow = fe.evaluate_task1_ecosystem(
        inhabitants=[{"species_id": "Channa_marulioides", "count": 1, "growth_stage": "remaja"}],
        panjang_cm=30, lebar_cm=30, tinggi_cm=70,
        filter_id="Filter_Hang_On_Back_HOB",
        hardscape_ids=[],
        water_source_id="Air_PDAM_Endapan",
        room_condition_id="Ruang_Biasa_Sejuk",
        lighting_id="Lampu_LED_Low_10W",
        co2_id="Setup_Tanpa_CO2",
    )
    print("Status:", t1_narrow["overall_status"])
    print("Warnings:", [(w["severity"], w["title"]) for w in t1_narrow["warnings"]])
    assert t1_narrow["overall_status"] == "BERISIKO_TINGGI"
    assert any(w["code"] == "Alert_Footprint_Too_Narrow" for w in t1_narrow["warnings"])

    print("\n=== TEST 2 & 3: CHECK ZERO NOISE (NO 'Step 1:' AND NO '|') ===")
    t2 = fe.evaluate_task2_acclimation(["Neocaridina_davidi", "Poecilia_reticulata"], long_travel_time=True)
    for rec in t2["recommendations"]:
        for st in rec.get("steps", []):
            assert not st.lower().startswith("step "), f"Found noisy prefix: {st}"
    print("Task 2 clean steps PASSED!")

    t3 = fe.evaluate_task3_feeding(["Paracheirodon_innesi", "Corydoras_panda"], care_goal="pertumbuhan")
    for rec in t3["recommendations"]:
        assert "|" not in rec.get("detail", ""), "Found noisy pipe separator!"
        assert rec.get("extra_tip") is not None
    print("Task 3 clean extra_tip PASSED!")

    print("\n=== TEST 4 & 5: BACKWARD CHAINING & COPPER BLOCK ===")
    t4 = be.diagnose_task4_troubleshooting(
        primary_complaint_id="Gejala_Tidak_Nafsu_Makan",
        target_species_id="Poecilia_reticulata",
        room_condition_id="Ruang_Ber_AC",
        has_heater=False,
        water_observations=["Tangki_Baru_Kurang_14_Hari", "Air_Berkabut_Putih"],
    )
    assert t4["overall_status"] == "TERDIAGNOSA"
    print("Task 4 proven causes:", len(t4["computed_metrics"]["proven_causes"]))

    t5 = be.diagnose_and_treat_task5(
        sick_species_id="Poecilia_reticulata",
        visual_symptom_ids=["Gejala_Bintik_Putih_Garam"],
        tankmate_species_ids=["Neocaridina_davidi"],
        has_invertebrates_manual_flag=True,
    )
    assert len(t5["blocked_items"]) == 1
    for rec in t5["recommendations"]:
        for st in rec.get("steps", []):
            assert not st.lower().startswith("step "), f"Found noisy prefix in Task 5: {st}"
    print("Task 5 copper block & clean workflow PASSED!")
    print("\n[ALL V3 BACKEND TESTS PASSED 100%!]")


if __name__ == "__main__":
    run_v3_tests()
