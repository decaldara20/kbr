from typing import Any, Dict, List, Optional
from forward_engine import AquariumForwardEngine
from trace_formatter import RuleTraceItem, clean_steps_list, format_warning


class AquariumBackwardDiagnosticEngine:
    """
    Mesin Penalaran Hybrid v3 (Backward Chaining -> Forward Chaining) untuk Task 4 & Task 5.
    Output sudah sepenuhnya dinormalisasi untuk pengguna awam (Human Layer) dengan
    pemisahan penuh dari jejak inferensi akademis (Reasoning Trace).
    """

    SYMPTOM_TO_CONDITION_KB = {
        "Gejala_Luka_Lecet_Sisik_Lepas": {
            "symptom_label": "Luka lecet, goresan merah, atau sisik terlepas (tanpa bintik putih atau kapas)",
            "condition_id": "Kondisi_Luka_Fisik_Mekanis",
            "condition_name": "Luka Fisik Mekanis / Sirip Robek Akibat Benturan atau Perkelahian",
            "is_physical_injury": True,
            "candidate_medications": [
                {
                    "id": "Obat_Acriflavine_Antibakteri",
                    "name": "Acriflavine HCl Antibakteri atau Rendaman Daun Ketapang (Bebas Tembaga)",
                    "is_copper_based": False,
                    "dosage_note": "Berikan 1 tetes per 2 liter air untuk mencegah infeksi sekunder pada luka, atau masukkan daun ketapang kering.",
                }
            ],
            "protocol_id": "Protokol_Perawatan_Luka_Fisik",
        },
        "Gejala_Bintik_Putih_Garam": {
            "symptom_label": "Bintik putih halus seperti taburan garam di kulit dan sirip",
            "condition_id": "Penyakit_Ich_White_Spot",
            "condition_name": "Penyakit Ich / White Spot (Ichthyophthirius multifiliis)",
            "is_physical_injury": False,
            "candidate_medications": [
                {
                    "id": "Obat_Copper_Sulfate_Ich",
                    "name": "Obat Anti-Parasit Berbahan Copper Sulfate (Tembaga)",
                    "is_copper_based": True,
                    "dosage_note": "Efektif membasmi parasit Ich di tangki khusus ikan, namun sangat beracun bagi udang dan keong.",
                },
                {
                    "id": "Obat_Methylene_Blue_NonCopper",
                    "name": "Methylene Blue Murni (Bebas Tembaga — Aman bagi Udang/Keong)",
                    "is_copper_based": False,
                    "dosage_note": "Gunakan 1 tetes per 4 liter air di wadah karantina dan hangatkan air perlahan ke 28–29°C.",
                },
            ],
            "protocol_id": "Protokol_Terapi_Aman_NonTembaga",
        },
        "Gejala_Sirip_Robek_Membusuk": {
            "symptom_label": "Ujung sirip geripis, membusuk, atau tampak garis putih kusam",
            "condition_id": "Penyakit_Fin_Rot_Bakteri",
            "condition_name": "Busuk Sirip / Fin Rot (Infeksi Bakteri)",
            "is_physical_injury": False,
            "candidate_medications": [
                {
                    "id": "Obat_Acriflavine_Antibakteri",
                    "name": "Acriflavine HCl Antibakteri (Bebas Tembaga)",
                    "is_copper_based": False,
                    "dosage_note": "Berikan 1 tetes per 2 liter air selama 3–5 hari disertai ganti air 30% setiap 2 hari.",
                }
            ],
            "protocol_id": "Protokol_Terapi_Aman_NonTembaga",
        },
        "Gejala_Kapas_Putih_Tubuh": {
            "symptom_label": "Tumbuh serabut putih lembut menyerupai kapas di kulit, mulut, atau luka",
            "condition_id": "Penyakit_Saprolegnia_Jamur",
            "condition_name": "Infeksi Jamur Kapas (Saprolegniasis)",
            "is_physical_injury": False,
            "candidate_medications": [
                {
                    "id": "Obat_Malachite_Green_CopperMix",
                    "name": "Obat Jamur & Parasit Campuran Tembaga (Malachite Green + Copper)",
                    "is_copper_based": True,
                    "dosage_note": "Obat jamur dosis kuat khusus ikan; tidak boleh dipakai jika ada udang atau keong.",
                },
                {
                    "id": "Obat_Methylene_Blue_NonCopper",
                    "name": "Methylene Blue Murni (Bebas Tembaga — Aman bagi Udang/Keong)",
                    "is_copper_based": False,
                    "dosage_note": "Rendam ikan di wadah karantina dengan dosis 1 tetes per 4 liter air dan aerasi lembut.",
                },
            ],
            "protocol_id": "Protokol_Terapi_Aman_NonTembaga",
        },
        "Gejala_Sisik_Nanas_Perut_Bengkak": {
            "symptom_label": "Sisik mengembang seperti buah nanas disertai perut membengkak",
            "condition_id": "Penyakit_Dropsy_Infeksi_Internal",
            "condition_name": "Dropsy / Sisik Nanas (Infeksi Bakteri Internal)",
            "is_physical_injury": False,
            "candidate_medications": [
                {
                    "id": "Obat_Garam_Ikan_dan_Metronidazole",
                    "name": "Terapi Garam Inggris (Epsom Salt) & Metronidazole",
                    "is_copper_based": False,
                    "dosage_note": "Isolasi ikan di wadah karantina dengan aerasi kuat, lalu berikan terapi Metronidazole dan garam inggris sesuai takaran.",
                }
            ],
            "protocol_id": "Protokol_Terapi_Aman_NonTembaga",
        },
        "Gejala_Insang_Merah_Megap": {
            "symptom_label": "Ikan megap-megap di permukaan air dengan insang tampak kemerahan",
            "condition_id": "Penyakit_Keracunan_Amonia_Nitrit",
            "condition_name": "Keracunan Amonia / Nitrit (Kualitas Air Kritis)",
            "is_physical_injury": False,
            "candidate_medications": [
                {
                    "id": "Obat_Water_Conditioner_Bakteri_Starter",
                    "name": "Water Conditioner Pengikat Amonia & Bakteri Starter",
                    "is_copper_based": False,
                    "dosage_note": "Segera ganti air 40–50% menggunakan air endapan bebas klorin, tambahkan bakteri starter, dan nyalakan aerasi maksimal.",
                }
            ],
            "protocol_id": "Protokol_Terapi_Aman_NonTembaga",
        },
        "Gejala_Tubuh_Berlendir_Garis_Merah": {
            "symptom_label": "Tubuh tampak berlendir pekat, berdebu keemasan, atau bergurat merah",
            "condition_id": "Penyakit_Velvet_Oodinium",
            "condition_name": "Penyakit Velvet / Karat Emas (Piscinoodinium)",
            "is_physical_injury": False,
            "candidate_medications": [
                {
                    "id": "Obat_Copper_Sulfate_Ich",
                    "name": "Obat Anti-Parasit Berbahan Copper Sulfate (Tembaga)",
                    "is_copper_based": True,
                    "dosage_note": "Membasmi parasit Velvet pada tangki karantina khusus ikan.",
                },
                {
                    "id": "Obat_Methylene_Blue_NonCopper",
                    "name": "Methylene Blue Murni + Gelapkan Akuarium (Bebas Tembaga)",
                    "is_copper_based": False,
                    "dosage_note": "Matikan lampu total selama 4–5 hari agar parasit tidak berfotosintesis dan berikan Methylene Blue di tangki karantina.",
                },
            ],
            "protocol_id": "Protokol_Terapi_Aman_NonTembaga",
        },
    }

    def __init__(self, forward_engine: AquariumForwardEngine):
        self.fe = forward_engine
        self.protocols = {p["id"]: p for p in self.fe.ext["task5_treatments"]}

    def diagnose_task4_troubleshooting(
        self,
        primary_complaint_id: str,
        target_species_id: Optional[str] = None,
        tankmate_species_ids: Optional[List[str]] = None,
        water_source_id: Optional[str] = None,
        room_condition_id: Optional[str] = None,
        has_heater: Optional[bool] = None,
        water_observations: Optional[List[str]] = None,
        is_chased_by_other_fish: Optional[bool] = None,
        visual_disease_symptoms: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        obs_set = set(water_observations or [])
        vis_syms = list(visual_disease_symptoms or [])
        all_sp_ids = []
        target_sp = self.fe.resolve_species(target_species_id) if target_species_id else None
        if target_sp:
            all_sp_ids.append(target_sp["Species_Individual"])

        tankmates = []
        for tm_id in (tankmate_species_ids or []):
            tm = self.fe.resolve_species(tm_id)
            if tm:
                tankmates.append(tm)
                if tm["Species_Individual"] not in all_sp_ids:
                    all_sp_ids.append(tm["Species_Individual"])

        sym_assertions = [(target_sp["Species_Individual"], primary_complaint_id)] if target_sp else []

        engine_mode, _ = self.fe._run_pellet_on_ephemeral_tank(
            species_ids=all_sp_ids,
            volume_l=40.0,
            total_bioload=max(1, len(all_sp_ids)),
            water_source_id=water_source_id,
            room_condition_id=room_condition_id,
            water_obs_ids=list(obs_set),
            symptom_assertions=sym_assertions,
        )

        proven_causes: List[Dict[str, Any]] = []
        recommendations: List[Dict[str, Any]] = []
        warnings: List[Dict[str, Any]] = []
        follow_up_questions: List[Dict[str, Any]] = []
        traces: List[RuleTraceItem] = []

        # GOAL 1: Klorin PDAM
        if water_source_id == "Air_PDAM_Langsung":
            proven_causes.append({
                "cause_id": "Stres_Klorin_Air_Baru",
                "title": "Iritasi Insang akibat Klorin/Kaporit (Air PDAM Langsung)",
                "priority": 1,
            })
            recommendations.append({
                "category": "Penanganan Darurat",
                "title": "Netralisir Klorin & Tingkatkan Oksigen",
                "detail": "Tuangkan obat anti-klorin (water conditioner) sesuai dosis kemasan dan nyalakan aerator agar ikan lebih mudah bernapas.",
            })
            traces.append(RuleTraceItem(
                rule_id="BC_Goal_01_Chlorine_Irritation",
                inference_type="BACKWARD_CHAINING",
                task_domain="Task 4: Diagnosa Kendala Akuarium",
                premises_matched=[f"Goal = {primary_complaint_id}", "hasWaterSource = Air_PDAM_Langsung"],
                inferred_conclusion="causedBy(Biota, Stres_Klorin_Air_Baru)",
                actionable_directive="Gunakan water conditioner anti-klorin segera.",
            ))

        # GOAL 2: Amonia / New Tank Syndrome
        ammonia_proxies = obs_set & {
            "Tangki_Baru_Kurang_14_Hari",
            "Air_Berkabut_Putih",
            "Air_Bau_Amis_Busuk",
            "Sisa_Pakan_Menumpuk",
        }
        if ammonia_proxies or primary_complaint_id == "Gejala_Insang_Merah_Megap":
            proven_causes.append({
                "cause_id": "Stres_Amonia_New_Tank",
                "title": "Kualitas Air Menurun / Indikasi Lonjakan Amonia (Tangki Belum Matang)",
                "priority": 1,
            })
            warnings.append(format_warning(
                code="Alert_Nitrogen_Cycle_Toxicity",
                severity="HIGH",
                title="Indikasi Penumpukan Amonia di Air",
                message="Kondisi air berkabut, bau amis, sisa pakan, atau akuarium baru (< 2 minggu) menandakan bakteri pengurai belum stabil sehingga membuat ikan stres.",
            ))
            recommendations.append({
                "category": "Perbaikan Kualitas Air",
                "title": "Ganti Air 30–50% & Puasakan Ikan 24 Jam",
                "steps": clean_steps_list([
                    "Sedot kotoran dan sisa pakan yang mengendap di dasar akuarium menggunakan selang sifon.",
                    "Buang 30–50% air lama lalu ganti dengan air endapan yang sudah diberi obat anti-klorin.",
                    "Puasakan ikan selama 24 jam agar produksi kotoran baru berhenti sementara.",
                    "Tuangkan bakteri starter sesuai dosis dan biarkan filter menyala 24 jam nonstop.",
                ]),
            })
            traces.append(RuleTraceItem(
                rule_id="BC_Goal_02_Ammonia_NewTank_Syndrome",
                inference_type="BACKWARD_CHAINING",
                task_domain="Task 4: Diagnosa Kendala Akuarium",
                premises_matched=[
                    f"Goal = {primary_complaint_id}",
                    f"Observasi air = {sorted(list(ammonia_proxies)) if ammonia_proxies else ['Gejala_Insang_Merah_Megap']}",
                ],
                inferred_conclusion="causedBy(Biota, Stres_Amonia_New_Tank) -> Mitigasi_Water_Change_Bakteri_Starter",
                actionable_directive="Lakukan water change 30-50%, puasa pakan 24 jam, dan tambahkan bakteri starter.",
            ))
        elif water_observations is None:
            follow_up_questions.append({
                "question_id": "q_ammonia_proxy",
                "question": "Apakah akuarium baru diisi air kurang dari 2 minggu, air tampak berkabut putih, atau tercium bau amis?",
                "maps_to_observations": ["Tangki_Baru_Kurang_14_Hari", "Air_Berkabut_Putih", "Air_Bau_Amis_Busuk"],
            })

        # GOAL 3: Suhu Dingin Ruang AC
        if room_condition_id == "Ruang_Ber_AC" and has_heater is False:
            proven_causes.append({
                "cause_id": "Stres_Suhu_Dingin_AC",
                "title": "Suhu Air Terlalu Dingin akibat Ruangan Ber-AC Tanpa Heater",
                "priority": 2,
            })
            recommendations.append({
                "category": "Stabilisasi Suhu",
                "title": "Pasang Heater Otomatis (Set 26–27°C)",
                "detail": "Suhu air yang terlalu dingin memperlambat metabolisme ikan tropis hingga mogok makan. Pasang heater otomatis atau pindahkan tangki menjauh dari hembusan AC.",
            })
            traces.append(RuleTraceItem(
                rule_id="BC_Goal_03_Cold_AC_Hypothermia",
                inference_type="BACKWARD_CHAINING",
                task_domain="Task 4: Diagnosa Kendala Akuarium",
                premises_matched=[f"Goal = {primary_complaint_id}", "hasRoomCondition = Ruang_Ber_AC", "has_heater = False"],
                inferred_conclusion="causedBy(Biota, Stres_Suhu_Dingin_AC) -> Mitigasi_Pasang_Heater_Stabilkan_Suhu",
                actionable_directive="Pasang heater otomatis pada akuarium.",
            ))
        elif room_condition_id is None:
            follow_up_questions.append({
                "question_id": "q_room_temp",
                "question": "Apakah akuarium diletakkan di ruangan ber-AC tanpa alat penghangat (heater)?",
                "maps_to_field": "room_condition_id = Ruang_Ber_AC & has_heater = False",
            })

        # GOAL 4: Stres Sosial / Bullying
        aggressive_mates = [tm["Common_Name_ID"] for tm in tankmates if tm["temperament"] in ("aggressive", "semi_aggressive")]
        if is_chased_by_other_fish or (target_sp and target_sp["temperament"] == "peaceful" and aggressive_mates):
            proven_causes.append({
                "cause_id": "Stres_Bullying_Teritorial",
                "title": "Stres Sosial akibat Dikejar Ikan yang Lebih Agresif",
                "priority": 2,
            })
            recommendations.append({
                "category": "Penataan Penghuni",
                "title": "Pisahkan Ikan Pengganggu & Tambahkan Tempat Berlindung",
                "detail": f"Pasang sekat akuarium atau pindahkan ikan agresif ({', '.join(aggressive_mates) if aggressive_mates else 'ikan yang mengejar'}), lalu tambahkan tanaman atau goa kecil.",
            })
            traces.append(RuleTraceItem(
                rule_id="BC_Goal_04_Social_Bullying",
                inference_type="BACKWARD_CHAINING",
                task_domain="Task 4: Diagnosa Kendala Akuarium",
                premises_matched=[f"Goal = {primary_complaint_id}", f"is_chased={is_chased_by_other_fish}, aggressive_mates={aggressive_mates}"],
                inferred_conclusion="causedBy(Biota, Stres_Bullying_Teritorial)",
                actionable_directive="Pisahkan ikan agresif dan tambahkan shelter.",
            ))
        elif is_chased_by_other_fish is None:
            follow_up_questions.append({
                "question_id": "q_bullying",
                "question": "Apakah ikan tersebut sering bersembunyi di pojok atau dikejar-kejar ikan lain?",
                "maps_to_field": "is_chased_by_other_fish = True",
            })

        # GOAL 5: Indikasi Awal Penyakit
        if vis_syms or primary_complaint_id == "Gejala_Gesek_Badan_Ke_Dekorasi":
            proven_causes.append({
                "cause_id": "Early_Parasite_Or_Disease",
                "title": "Indikasi Awal Iritasi Parasit atau Penyakit Kulit",
                "priority": 1,
            })
            recommendations.append({
                "category": "Pemeriksaan Lanjutan",
                "title": "Periksa Fisik Ikan & Lanjut ke Task 5 (Pengobatan)",
                "detail": "Amati tubuh dan sirip ikan secara saksama apakah terdapat bintik putih, serabut kapas, atau sirip sobek, lalu gunakan Modul Task 5 untuk memilih obat yang aman.",
            })
            traces.append(RuleTraceItem(
                rule_id="BC_Goal_05_Early_Disease_Sign",
                inference_type="BACKWARD_CHAINING",
                task_domain="Task 4: Diagnosa Kendala Akuarium",
                premises_matched=[f"Goal = {primary_complaint_id}", f"visual_symptoms={vis_syms}"],
                inferred_conclusion="Arahkan ke Task 5 (Pathology & Safe Treatment)",
                actionable_directive="Lakukan pengecekan visual pada tubuh ikan.",
            ))

        if proven_causes:
            status = "TERDIAGNOSA"
            summary = f"Berhasil mengidentifikasi {len(proven_causes)} penyebab utama kendala akuarium berdasarkan pengamatan Anda."
        else:
            status = "BUTUH_OBSERVASI_LANJUTAN"
            summary = "Keluhan awal sudah dicatat. Silakan lengkapi pengamatan kondisi air, ruangan, atau interaksi antar-ikan untuk memastikan penyebabnya."

        return {
            "engine_mode": engine_mode,
            "overall_status": status,
            "summary": summary,
            "display_metrics": [
                {"label": "Akar Penyebab Terbukti", "value": f"{len(proven_causes)} Faktor", "tone": "warning" if proven_causes else "neutral"},
                {"label": "Langkah Mitigasi", "value": f"{len(recommendations)} Tindakan", "tone": "good" if recommendations else "neutral"},
            ],
            "computed_metrics": {
                "primary_complaint": primary_complaint_id,
                "proven_causes_count": len(proven_causes),
                "proven_causes": proven_causes,
            },
            "warnings": warnings,
            "recommendations": recommendations,
            "follow_up_questions": follow_up_questions,
            "reasoning_trace": traces,
        }

    def diagnose_and_treat_task5(
        self,
        sick_species_id: str,
        visual_symptom_ids: List[str],
        tankmate_species_ids: Optional[List[str]] = None,
        has_invertebrates_manual_flag: bool = False,
    ) -> Dict[str, Any]:
        sick_sp = self.fe.resolve_species(sick_species_id)
        sick_sp_id = sick_sp["Species_Individual"] if sick_sp else sick_species_id
        sick_sp_name = sick_sp["Common_Name_ID"] if sick_sp else sick_species_id

        all_sp_ids = [sick_sp_id]
        sensitive_inhabitants: List[str] = []

        if sick_sp and bool(sick_sp.get("copperSensitivity")):
            sensitive_inhabitants.append(sick_sp_name)

        for tm_id in (tankmate_species_ids or []):
            tm = self.fe.resolve_species(tm_id)
            if tm:
                if tm["Species_Individual"] not in all_sp_ids:
                    all_sp_ids.append(tm["Species_Individual"])
                if bool(tm.get("copperSensitivity")):
                    sensitive_inhabitants.append(tm["Common_Name_ID"])

        sym_assertions = [(sick_sp_id, sym_id) for sym_id in visual_symptom_ids]

        engine_mode, _ = self.fe._run_pellet_on_ephemeral_tank(
            species_ids=all_sp_ids,
            volume_l=30.0,
            total_bioload=max(1, len(all_sp_ids)),
            manual_invertebrate_flag=has_invertebrates_manual_flag,
            symptom_assertions=sym_assertions,
        )

        copper_sensitive_tank = bool(sensitive_inhabitants) or bool(has_invertebrates_manual_flag)

        diagnoses: List[Dict[str, Any]] = []
        safe_recommendations: List[Dict[str, Any]] = []
        blocked_items: List[Dict[str, Any]] = []
        warnings: List[Dict[str, Any]] = []
        traces: List[RuleTraceItem] = []
        selected_protocol_ids: List[str] = []

        for sym_id in visual_symptom_ids:
            kb_entry = self.SYMPTOM_TO_CONDITION_KB.get(sym_id)
            if not kb_entry:
                continue

            diagnoses.append({
                "condition_id": kb_entry["condition_id"],
                "condition_name": kb_entry["condition_name"],
                "category": "Luka Fisik Mekanis" if kb_entry["is_physical_injury"] else "Infeksi / Penyakit",
            })

            traces.append(RuleTraceItem(
                rule_id="Rule_16_Symptom_To_Diagnosis",
                inference_type="BACKWARD_CHAINING",
                task_domain="Task 5: Alur Pengobatan",
                premises_matched=[f"Biota sakit = {sick_sp_name}", f"hasSymptom = {sym_id}"],
                inferred_conclusion=f"diagnosedWith({sick_sp_id}, {kb_entry['condition_id']})",
                actionable_directive=f"Teridentifikasi sebagai {kb_entry['condition_name']}.",
            ))

            if kb_entry["protocol_id"] not in selected_protocol_ids:
                selected_protocol_ids.append(kb_entry["protocol_id"])

            for med in kb_entry["candidate_medications"]:
                if med["is_copper_based"] and copper_sensitive_tank:
                    reason_src = (
                        f"terdapat biota sensitif tembaga ({', '.join(sensitive_inhabitants)})"
                        if sensitive_inhabitants
                        else "terkonfirmasi adanya udang atau keong hias di akuarium"
                    )
                    blocked_items.append({
                        "medication_id": med["id"],
                        "medication_name": med["name"],
                        "reason": f"Obat ini mengandung tembaga (Copper) yang sangat beracun bagi udang/keong karena {reason_src}.",
                    })
                    traces.append(RuleTraceItem(
                        rule_id="Rule_18A_18B_Copper_Medication_Contraindication",
                        inference_type="FORWARD_CHAINING",
                        task_domain="Task 5: Alur Pengobatan",
                        premises_matched=[f"Kandidat obat = {med['id']} (Obat_Berbahan_Tembaga)", f"Sensitivitas tembaga = True ({reason_src})"],
                        inferred_conclusion=f"blockedMedicationInTank({med['id']}) & triggersAnomaly(Alert_Copper_Toxicity_Contraindication)",
                        actionable_directive=f"Hindari {med['name']} dan gunakan alternatif bebas tembaga.",
                    ))
                else:
                    if not any(r.get("medication_id") == med["id"] for r in safe_recommendations):
                        safe_recommendations.append({
                            "category": "Rekomendasi Obat Aman",
                            "medication_id": med["id"],
                            "title": med["name"],
                            "detail": med["dosage_note"],
                            "copper_free": not med["is_copper_based"],
                        })
                        traces.append(RuleTraceItem(
                            rule_id="Rule_17_Safe_Medication_Selection",
                            inference_type="FORWARD_CHAINING",
                            task_domain="Task 5: Alur Pengobatan",
                            premises_matched=[f"diagnosedWith = {kb_entry['condition_id']}", f"Copper-safe check = PASSED"],
                            inferred_conclusion=f"recommendedTreatment({sick_sp_id}, {med['id']})",
                            actionable_directive=med["dosage_note"],
                        ))

        if blocked_items:
            warnings.append(format_warning(
                code="Alert_Copper_Toxicity_Contraindication",
                severity="HIGH",
                title="Obat Berbahan Tembaga Diblokir Demi Keselamatan Udang/Keong",
                message="Sistem secara otomatis menyaring dan memblokir obat yang mengandung tembaga (Copper) agar tidak meracuni udang atau keong hias di akuarium Anda.",
            ))

        workflow_steps = []
        for pid in selected_protocol_ids:
            proto = self.protocols.get(pid)
            if proto:
                workflow_steps.append({
                    "category": "Urutan Langkah Pengobatan",
                    "protocol_id": proto["id"],
                    "title": proto["label"],
                    "steps": clean_steps_list(proto["steps"]),
                })

        return {
            "engine_mode": engine_mode,
            "overall_status": "TERDIAGNOSA" if diagnoses else "BUTUH_OBSERVASI_LANJUTAN",
            "summary": (
                f"Hasil diagnosa untuk {sick_sp_name}: {', '.join(d['condition_name'] for d in diagnoses)}. "
                f"Tersedia {len(safe_recommendations)} pilihan terapi aman"
                + (f" dan {len(blocked_items)} obat berisiko tinggi telah diblokir." if blocked_items else ".")
            ),
            "display_metrics": [
                {"label": "Biota Terdampak", "value": sick_sp_name, "tone": "neutral"},
                {"label": "Kondisi Terdeteksi", "value": f"{len(diagnoses)} Diagnosa", "tone": "warning"},
                {"label": "Status Keamanan Tembaga", "value": "Wajib Bebas Tembaga" if copper_sensitive_tank else "Standar Ikan", "tone": "danger" if blocked_items else "good"},
            ],
            "computed_metrics": {
                "sick_species": sick_sp_name,
                "diagnoses": diagnoses,
                "copper_sensitive_tank": copper_sensitive_tank,
                "sensitive_inhabitants": sensitive_inhabitants,
            },
            "warnings": warnings,
            "recommendations": safe_recommendations + workflow_steps,
            "blocked_items": blocked_items,
            "reasoning_trace": traces,
        }
