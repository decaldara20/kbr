import json
import os
import xml.etree.ElementTree as ET
from xml.dom import minidom
import pandas as pd

# ==============================================================================
# TAHAP 2: PEMUTAKHIRAN ONTOLOGI & ATURAN SWRL v2 (aquarium_kbr_v3.owl)
# Cakupan: 5 Task Final KBR Ramah Pengguna Awam (Tanpa Alat Ukur Teknis)
# Input  : ikan_air_tawar_master.csv, abox_species_curated_v3.csv, knowledge_extensions_v2.json
# Output : aquarium_kbr_v3.owl
# ==============================================================================

df_master = pd.read_csv("ikan_air_tawar_master.csv")
df_abox = pd.read_csv("abox_species_curated_v3.csv")
with open("knowledge_extensions_v2.json", "r", encoding="utf-8") as f:
    ext = json.load(f)

BASE_IRI = "http://www.semanticweb.org/team7/ontologies/2026/aquarium-expert-system"
NS = BASE_IRI + "#"
RDF_NS = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
RDFS_NS = "http://www.w3.org/2000/01/rdf-schema#"
OWL_NS = "http://www.w3.org/2002/07/owl#"
XSD_NS = "http://www.w3.org/2001/XMLSchema#"
SWRL_NS = "http://www.w3.org/2003/11/swrl#"
SWRLB_NS = "http://www.w3.org/2003/11/swrlb#"

ET.register_namespace("", NS)
ET.register_namespace("rdf", RDF_NS)
ET.register_namespace("rdfs", RDFS_NS)
ET.register_namespace("owl", OWL_NS)
ET.register_namespace("xsd", XSD_NS)
ET.register_namespace("swrl", SWRL_NS)
ET.register_namespace("swrlb", SWRLB_NS)

rdf_root = ET.Element(f"{{{RDF_NS}}}RDF", {"xml:base": BASE_IRI})
ont = ET.SubElement(rdf_root, f"{{{OWL_NS}}}Ontology", {f"{{{RDF_NS}}}about": BASE_IRI})
comment = ET.SubElement(ont, f"{{{RDFS_NS}}}comment")
comment.text = "Knowledge Base Reasoning (Team 7) v3.0 - Dual-Horizon Growth Stage & Footprint Beginner-Friendly Freshwater Aquarium Expert System (5 Final Tasks + Qualitative Proxies + 25 SWRL Rules)"

def add_class(class_name, parent_name=None):
    cls = ET.SubElement(rdf_root, f"{{{OWL_NS}}}Class", {f"{{{RDF_NS}}}about": f"{NS}{class_name}"})
    if parent_name:
        ET.SubElement(cls, f"{{{RDFS_NS}}}subClassOf", {f"{{{RDF_NS}}}resource": f"{NS}{parent_name}"})
    return cls

def add_object_property(prop_name, domain_name, range_name):
    prop = ET.SubElement(rdf_root, f"{{{OWL_NS}}}ObjectProperty", {f"{{{RDF_NS}}}about": f"{NS}{prop_name}"})
    ET.SubElement(prop, f"{{{RDFS_NS}}}domain", {f"{{{RDF_NS}}}resource": f"{NS}{domain_name}"})
    ET.SubElement(prop, f"{{{RDFS_NS}}}range", {f"{{{RDF_NS}}}resource": f"{NS}{range_name}"})

def add_data_property(prop_name, domain_name, xsd_type):
    prop = ET.SubElement(rdf_root, f"{{{OWL_NS}}}DatatypeProperty", {f"{{{RDF_NS}}}about": f"{NS}{prop_name}"})
    ET.SubElement(prop, f"{{{RDFS_NS}}}domain", {f"{{{RDF_NS}}}resource": f"{NS}{domain_name}"})
    ET.SubElement(prop, f"{{{RDFS_NS}}}range", {f"{{{RDF_NS}}}resource": f"{XSD_NS}{xsd_type}"})

def add_has_value_restriction(target_class_el, prop_name, literal_val, xsd_type):
    sub_el = ET.SubElement(target_class_el, f"{{{RDFS_NS}}}subClassOf")
    rest = ET.SubElement(sub_el, f"{{{OWL_NS}}}Restriction")
    ET.SubElement(rest, f"{{{OWL_NS}}}onProperty", {f"{{{RDF_NS}}}resource": f"{NS}{prop_name}"})
    hv = ET.SubElement(rest, f"{{{OWL_NS}}}hasValue", {f"{{{RDF_NS}}}datatype": f"{XSD_NS}{xsd_type}"})
    hv.text = str(literal_val)

def add_defined_biota_class(class_name, prop_name, literal_val, xsd_type):
    cls = ET.SubElement(rdf_root, f"{{{OWL_NS}}}Class", {f"{{{RDF_NS}}}about": f"{NS}{class_name}"})
    ET.SubElement(cls, f"{{{RDFS_NS}}}subClassOf", {f"{{{RDF_NS}}}resource": f"{NS}Biota_Akuarium"})
    eq = ET.SubElement(cls, f"{{{OWL_NS}}}equivalentClass")
    owl_cls = ET.SubElement(eq, f"{{{OWL_NS}}}Class")
    inter = ET.SubElement(owl_cls, f"{{{OWL_NS}}}intersectionOf", {f"{{{RDF_NS}}}parseType": "Collection"})
    ET.SubElement(inter, f"{{{OWL_NS}}}Class", {f"{{{RDF_NS}}}about": f"{NS}Biota_Akuarium"})
    rest = ET.SubElement(inter, f"{{{OWL_NS}}}Restriction")
    ET.SubElement(rest, f"{{{OWL_NS}}}onProperty", {f"{{{RDF_NS}}}resource": f"{NS}{prop_name}"})
    hv = ET.SubElement(rest, f"{{{OWL_NS}}}hasValue", {f"{{{RDF_NS}}}datatype": f"{XSD_NS}{xsd_type}"})
    hv.text = str(literal_val)

def add_individual(ind_name, class_names, obj_props=None, data_props=None, label=None):
    ind = ET.SubElement(rdf_root, f"{{{OWL_NS}}}NamedIndividual", {f"{{{RDF_NS}}}about": f"{NS}{ind_name}"})
    for c in class_names:
        ET.SubElement(ind, f"{{{RDF_NS}}}type", {f"{{{RDF_NS}}}resource": f"{NS}{c}"})
    if label:
        lbl = ET.SubElement(ind, f"{{{RDFS_NS}}}label")
        lbl.text = str(label)
    if obj_props:
        for p_name, target_ind in obj_props:
            ET.SubElement(ind, f"{{{NS}}}{p_name}", {f"{{{RDF_NS}}}resource": f"{NS}{target_ind}"})
    if data_props:
        for p_name, val, xsd_type in data_props:
            el = ET.SubElement(ind, f"{{{NS}}}{p_name}", {f"{{{RDF_NS}}}datatype": f"{XSD_NS}{xsd_type}"})
            if xsd_type == "boolean":
                el.text = "true" if bool(val) else "false"
            else:
                el.text = str(val)
    return ind

# --- 1. DOMAIN TBOX HIERARCHY (v2 - Expanded for 5 Final Tasks & Awam Proxies) ---
domain_hierarchy = [
    ("Biota_Akuarium", None),
    ("Tangki_Akuarium", None),
    ("Infrastruktur_Tangki", None),
    ("Sistem_Filtrasi", "Infrastruktur_Tangki"),
    ("Filter_Mekanis", "Sistem_Filtrasi"),
    ("Filter_Biologis", "Sistem_Filtrasi"),
    ("Filter_Kimiawi", "Sistem_Filtrasi"),
    ("Tanpa_Filter", "Sistem_Filtrasi"),
    ("Pencahayaan", "Infrastruktur_Tangki"),
    ("Lampu_Low_Light", "Pencahayaan"),
    ("Lampu_Medium_Light", "Pencahayaan"),
    ("Lampu_High_Light", "Pencahayaan"),
    ("Sistem_CO2", "Infrastruktur_Tangki"),
    ("Tanpa_CO2", "Sistem_CO2"),
    ("CO2_DIY", "Sistem_CO2"),
    ("CO2_Tabung_Pressurized", "Sistem_CO2"),
    ("Perangkat_Pendukung", "Infrastruktur_Tangki"),
    ("Dekorasi_Pelindung", "Infrastruktur_Tangki"),
    ("Hardscape_dan_Substrat", None),
    ("Hardscape_Alkalin", "Hardscape_dan_Substrat"),
    ("Hardscape_Asam", "Hardscape_dan_Substrat"),
    ("Hardscape_Netral", "Hardscape_dan_Substrat"),
    ("Proksi_Lingkungan_Awam", None),
    ("Sumber_Air", "Proksi_Lingkungan_Awam"),
    ("Kondisi_Ruangan", "Proksi_Lingkungan_Awam"),
    ("Observasi_Kondisi_Air", "Proksi_Lingkungan_Awam"),
    ("Nutrisi_dan_Aklimatisasi", None),
    ("Jenis_Pakan", "Nutrisi_dan_Aklimatisasi"),
    ("Protokol_Aklimatisasi", "Nutrisi_dan_Aklimatisasi"),
    ("Parameter_Air", None),
    ("Senyawa_Siklus_Nitrogen", "Parameter_Air"),
    ("Amonia_NH3", "Senyawa_Siklus_Nitrogen"),
    ("Nitrit_NO2", "Senyawa_Siklus_Nitrogen"),
    ("Nitrat_NO3", "Senyawa_Siklus_Nitrogen"),
    ("Anomali_Ekosistem", "Parameter_Air"),
    ("Algae_Bloom", "Anomali_Ekosistem"),
    ("Ammonia_Spike", "Anomali_Ekosistem"),
    ("PH_Conflict_Alert", "Anomali_Ekosistem"),
    ("Overstocking_Warning", "Anomali_Ekosistem"),
    ("Predation_Risk", "Anomali_Ekosistem"),
    ("Copper_Toxicity_Alert", "Anomali_Ekosistem"),
    ("Chlorine_Toxicity_Alert", "Anomali_Ekosistem"),
    ("Temperature_Alert", "Anomali_Ekosistem"),
    ("Penyebab_Non_Penyakit", "Parameter_Air"),
    ("Tindakan_Mitigasi", "Parameter_Air"),
    ("Penyakit_dan_Obat", None),
    ("Gejala_Klinis", "Penyakit_dan_Obat"),
    ("Penyakit_Ikan", "Penyakit_dan_Obat"),
    ("Luka_Fisik_Mekanis", "Penyakit_Ikan"),
    ("Obat_Akuarium", "Penyakit_dan_Obat"),
    ("Obat_Berbahan_Tembaga", "Obat_Akuarium"),
    ("Obat_Non_Tembaga", "Obat_Akuarium"),
    ("Alur_Pengobatan_Bertahap", "Penyakit_dan_Obat"),
]
for cls_name, parent in domain_hierarchy:
    add_class(cls_name, parent)

# --- 2. OBJECT PROPERTIES ---
object_properties = [
    ("hasInhabitant", "Tangki_Akuarium", "Biota_Akuarium"),
    ("hasFilter", "Tangki_Akuarium", "Sistem_Filtrasi"),
    ("hasLighting", "Tangki_Akuarium", "Pencahayaan"),
    ("hasCO2System", "Tangki_Akuarium", "Sistem_CO2"),
    ("hasHardscape", "Tangki_Akuarium", "Hardscape_dan_Substrat"),
    ("hasWaterSource", "Tangki_Akuarium", "Sumber_Air"),
    ("hasRoomCondition", "Tangki_Akuarium", "Kondisi_Ruangan"),
    ("hasWaterObservation", "Tangki_Akuarium", "Observasi_Kondisi_Air"),
    ("hasSupportingEquipment", "Tangki_Akuarium", "Perangkat_Pendukung"),
    ("hasDecor", "Tangki_Akuarium", "Dekorasi_Pelindung"),
    ("recommendsEquipment", "Tangki_Akuarium", "Perangkat_Pendukung"),
    ("recommendedAcclimation", "Biota_Akuarium", "Protokol_Aklimatisasi"),
    ("recommendedFeed", "Biota_Akuarium", "Jenis_Pakan"),
    ("hasSymptom", "Biota_Akuarium", "Gejala_Klinis"),
    ("hasCharacteristicSymptom", "Penyakit_Ikan", "Gejala_Klinis"),
    ("diagnosedWith", "Biota_Akuarium", "Penyakit_Ikan"),
    ("causedBy", "Biota_Akuarium", "Penyebab_Non_Penyakit"),
    ("mitigatedBy", "Tangki_Akuarium", "Tindakan_Mitigasi"),
    ("treatedWith", "Penyakit_Ikan", "Obat_Akuarium"),
    ("recommendedTreatment", "Biota_Akuarium", "Obat_Akuarium"),
    ("hasTreatmentProtocol", "Biota_Akuarium", "Alur_Pengobatan_Bertahap"),
    ("contraindicatedWith", "Obat_Akuarium", "Biota_Akuarium"),
    ("blockedMedicationInTank", "Tangki_Akuarium", "Obat_Akuarium"),
    ("preysOn", "Biota_Akuarium", "Biota_Akuarium"),
    ("incompatibleWith", "Biota_Akuarium", "Biota_Akuarium"),
    ("triggersAnomaly", "Tangki_Akuarium", "Anomali_Ekosistem"),
]
for op, dom, rng in object_properties:
    add_object_property(op, dom, rng)

# --- 3. DATA PROPERTIES ---
data_properties = [
    ("hasCommonNameID", "Biota_Akuarium", "string"),
    ("hasAuthorship", "Biota_Akuarium", "string"),
    ("hasDietType", "Biota_Akuarium", "string"),
    ("hasTemperament", "Biota_Akuarium", "string"),
    ("hasSwimmingZone", "Biota_Akuarium", "string"),
    ("hasOsmoticSensitivity", "Biota_Akuarium", "string"),
    ("hasMaxSizeCm", "Biota_Akuarium", "float"),
    ("hasMinTankSizeL", "Biota_Akuarium", "float"),
    ("hasSizeBabyCm", "Biota_Akuarium", "float"),
    ("hasSizeJuvenileCm", "Biota_Akuarium", "float"),
    ("hasMinTankBabyL", "Biota_Akuarium", "float"),
    ("hasMinTankJuvenileL", "Biota_Akuarium", "float"),
    ("hasMinLengthBabyCm", "Biota_Akuarium", "float"),
    ("hasMinWidthBabyCm", "Biota_Akuarium", "float"),
    ("hasMinLengthJuvenileCm", "Biota_Akuarium", "float"),
    ("hasMinWidthJuvenileCm", "Biota_Akuarium", "float"),
    ("hasMinLengthAdultCm", "Biota_Akuarium", "float"),
    ("hasMinWidthAdultCm", "Biota_Akuarium", "float"),
    ("hasTankLengthCm", "Tangki_Akuarium", "float"),
    ("hasTankWidthCm", "Tangki_Akuarium", "float"),
    ("hasMinPH", "Biota_Akuarium", "float"),
    ("hasMaxPH", "Biota_Akuarium", "float"),
    ("hasMinTempC", "Biota_Akuarium", "float"),
    ("hasMaxTempC", "Biota_Akuarium", "float"),
    ("hasCopperSensitivity", "Biota_Akuarium", "boolean"),
    ("hasBioloadScore", "Biota_Akuarium", "integer"),
    ("hasSchoolingMin", "Biota_Akuarium", "integer"),
    ("hasTankVolumeL", "Tangki_Akuarium", "float"),
    ("hasTotalBioload", "Tangki_Akuarium", "integer"),
    ("hasLightHoursPerDay", "Tangki_Akuarium", "integer"),
    ("hasManualInvertebrateFlag", "Tangki_Akuarium", "boolean"),
    ("hasLongTravelTime", "Tangki_Akuarium", "boolean"),
    ("hasFiltrationPower", "Sistem_Filtrasi", "integer"),
    ("hasPHShiftDirection", "Hardscape_dan_Substrat", "string"),
    ("hasDurationMinutes", "Protokol_Aklimatisasi", "integer"),
    ("hasProcedureSteps", "Protokol_Aklimatisasi", "string"),
    ("hasFeedingSchedule", "Jenis_Pakan", "string"),
]
for dp, dom, xsd in data_properties:
    add_data_property(dp, dom, xsd)

# --- 4. LAPIS 1 & 2: FULL TAXONOMY & CLASS AXIOMS ---
class_elements = {}
for o in sorted(df_master["Order_Class"].dropna().unique()):
    class_elements[o] = add_class(o, "Biota_Akuarium")

for _, r in df_master[["Order_Class", "Family_Class"]].drop_duplicates().iterrows():
    if r["Family_Class"] not in class_elements:
        class_elements[r["Family_Class"]] = add_class(r["Family_Class"], r["Order_Class"])

for _, r in df_master[["Family_Class", "Genus_Class"]].drop_duplicates().iterrows():
    if r["Genus_Class"] not in class_elements:
        class_elements[r["Genus_Class"]] = add_class(r["Genus_Class"], r["Family_Class"])

for taxon in ["Atyidae", "Neritidae"]:
    if taxon in class_elements:
        add_has_value_restriction(class_elements[taxon], "hasCopperSensitivity", "true", "boolean")
        add_has_value_restriction(class_elements[taxon], "hasOsmoticSensitivity", "high", "string")

carnivore_taxa = ["Channidae", "Osteoglossidae", "Arapaimidae", "Notopteridae", "Clariidae", "Cynodontidae", "Pygocentrus", "Serrasalmus", "Astronotus", "Phractocephalus"]
for taxon in carnivore_taxa:
    if taxon in class_elements:
        add_has_value_restriction(class_elements[taxon], "hasDietType", "carnivore", "string")

defined_classes = [
    ("CopperSensitiveBiota", "hasCopperSensitivity", "true", "boolean"),
    ("HighOsmoticSensitivityBiota", "hasOsmoticSensitivity", "high", "string"),
    ("TopDwellerBiota", "hasSwimmingZone", "top", "string"),
    ("MiddleDwellerBiota", "hasSwimmingZone", "middle", "string"),
    ("BottomDwellerBiota", "hasSwimmingZone", "bottom", "string"),
    ("CarnivorousBiota", "hasDietType", "carnivore", "string"),
    ("HerbivorousBiota", "hasDietType", "herbivore", "string"),
    ("OmnivorousBiota", "hasDietType", "omnivore", "string"),
    ("PeacefulBiota", "hasTemperament", "peaceful", "string"),
    ("SemiAggressiveBiota", "hasTemperament", "semi_aggressive", "string"),
    ("AggressiveBiota", "hasTemperament", "aggressive", "string"),
]
for cls_n, prop_n, val, xsd_t in defined_classes:
    add_defined_biota_class(cls_n, prop_n, val, xsd_t)

# --- 5. POPULATE ABOX: 180 CURATED SPECIES (WITH SWIMMING ZONE & OSMOTIC SENSITIVITY) ---
species_ids = []
for _, row in df_abox.iterrows():
    sp_id = row["Species_Individual"]
    species_ids.append(sp_id)
    genus_cls = row["Genus_Class"]
    d_props = [
        ("hasCommonNameID", row["Common_Name_ID"], "string"),
        ("hasAuthorship", row["Authorship_Property"], "string"),
        ("hasDietType", row["dietType"], "string"),
        ("hasTemperament", row["temperament"], "string"),
        ("hasSwimmingZone", row["swimmingZone"], "string"),
        ("hasOsmoticSensitivity", row["osmoticSensitivity"], "string"),
        ("hasMaxSizeCm", float(row["maxSize_cm"]), "float"),
        ("hasMinTankSizeL", float(row["minTankSize_L"]), "float"),
        ("hasSizeBabyCm", float(row["size_baby_cm"]), "float"),
        ("hasSizeJuvenileCm", float(row["size_juvenile_cm"]), "float"),
        ("hasMinTankBabyL", float(row["minTank_baby_L"]), "float"),
        ("hasMinTankJuvenileL", float(row["minTank_juvenile_L"]), "float"),
        ("hasMinLengthBabyCm", float(row["minLength_baby_cm"]), "float"),
        ("hasMinWidthBabyCm", float(row["minWidth_baby_cm"]), "float"),
        ("hasMinLengthJuvenileCm", float(row["minLength_juvenile_cm"]), "float"),
        ("hasMinWidthJuvenileCm", float(row["minWidth_juvenile_cm"]), "float"),
        ("hasMinLengthAdultCm", float(row["minLength_adult_cm"]), "float"),
        ("hasMinWidthAdultCm", float(row["minWidth_adult_cm"]), "float"),
        ("hasMinPH", float(row["min_pH"]), "float"),
        ("hasMaxPH", float(row["max_pH"]), "float"),
        ("hasMinTempC", float(row["min_temp_C"]), "float"),
        ("hasMaxTempC", float(row["max_temp_C"]), "float"),
        ("hasCopperSensitivity", bool(row["copperSensitivity"]), "boolean"),
        ("hasBioloadScore", int(row["bioloadScore"]), "integer"),
        ("hasSchoolingMin", int(row["schoolingMin"]), "integer"),
    ]
    add_individual(sp_id, [genus_cls], data_props=d_props, label=row["Common_Name_ID"])

all_diff = ET.SubElement(rdf_root, f"{{{OWL_NS}}}AllDifferent")
members = ET.SubElement(all_diff, f"{{{OWL_NS}}}distinctMembers", {f"{{{RDF_NS}}}parseType": "Collection"})
for sp_id in species_ids:
    ET.SubElement(members, f"{{{RDF_NS}}}Description", {f"{{{RDF_NS}}}about": f"{NS}{sp_id}"})

# --- 6. POPULATE ABOX: INFRASTRUCTURE, PROXIES, FEED, ACCLIMATION, PATHOLOGY, ALERTS ---
filters = [
    ("Tanpa_Filter_Wadah_Polos", ["Tanpa_Filter"], 1, "Tanpa Filter (Wadah Soliter / Toples)"),
    ("Filter_Sponge_Sederhana", ["Filter_Biologis"], 3, "Filter Sponge / Bio-Foam"),
    ("Filter_Internal_Powerhead", ["Filter_Mekanis"], 6, "Filter Internal Celup"),
    ("Filter_Hang_On_Back_HOB", ["Filter_Mekanis"], 8, "Filter Gantung (HOB)"),
    ("Filter_Top_Box_Standar", ["Filter_Mekanis"], 12, "Filter Talang / Top Filter"),
    ("Filter_Canister_Eksternal", ["Filter_Biologis"], 20, "Filter Canister Eksternal"),
    ("Filter_Sump_Bottom", ["Filter_Biologis"], 30, "Filter Sump Bawah"),
]
for f_id, f_cls, pwr, lbl in filters:
    add_individual(f_id, f_cls, data_props=[("hasFiltrationPower", pwr, "integer")], label=lbl)

for l_id, l_cls, lbl in [
    ("Lampu_LED_Low_10W", ["Lampu_Low_Light"], "Lampu LED Low Light"),
    ("Lampu_LED_Medium_24W", ["Lampu_Medium_Light"], "Lampu LED Medium Light"),
    ("Lampu_WRGB_High_50W", ["Lampu_High_Light"], "Lampu WRGB High Light"),
]:
    add_individual(l_id, l_cls, label=lbl)

for c_id, c_cls, lbl in [
    ("Setup_Tanpa_CO2", ["Tanpa_CO2"], "Tanpa Injeksi CO2 (Low-Tech)"),
    ("Setup_CO2_DIY_Ragul", ["CO2_DIY"], "Sistem CO2 DIY"),
    ("Setup_CO2_Tabung_Silinder", ["CO2_Tabung_Pressurized"], "Sistem CO2 Tabung Pressurized"),
]:
    add_individual(c_id, c_cls, label=lbl)

for h_id, h_cls, shift, lbl in [
    ("Batu_Kapur_Seiryu", ["Hardscape_Alkalin"], "alkaline", "Batu Seiryu / Batu Kapur (Menaikkan pH)"),
    ("Karang_Jahe_Crushed_Coral", ["Hardscape_Alkalin"], "alkaline", "Karang Jahe (Menaikkan pH & KH)"),
    ("Daun_Ketapang_Kering", ["Hardscape_Asam"], "acidic", "Daun Ketapang (Menurunkan pH / Tanin)"),
    ("Kayu_Rasamala_Driftwood", ["Hardscape_Asam"], "acidic", "Kayu Rasamala / Bakau (Menurunkan pH)"),
    ("Aquasoil_Aktif_Humic", ["Hardscape_Asam"], "acidic", "Substrat Aquasoil Aktif (Buffer pH Asam)"),
    ("Batu_Lava_Rock_Merah", ["Hardscape_Netral"], "neutral", "Batu Lava Rock (Netral / Porous)"),
    ("Pasir_Silika_Putih", ["Hardscape_Netral"], "neutral", "Pasir Silika Netral"),
]:
    add_individual(h_id, h_cls, data_props=[("hasPHShiftDirection", shift, "string")], label=lbl)

# Water sources, Room conditions, Water observations, Supporting equipment
for ws in ext["water_sources"]:
    add_individual(ws["id"], ["Sumber_Air"], label=ws["label"])

for rc in ext["room_conditions"]:
    add_individual(rc["id"], ["Kondisi_Ruangan"], label=rc["label"])

for wo in ext["water_observations"]:
    add_individual(wo["id"], ["Observasi_Kondisi_Air"], label=wo["label"])

for eq in ext["supporting_equipment"]:
    add_individual(eq["id"], [eq["class"]], label=eq["label"])

# Acclimation protocols & Feed types
for acc in ext["acclimation_protocols"]:
    add_individual(
        acc["id"],
        ["Protokol_Aklimatisasi"],
        data_props=[
            ("hasDurationMinutes", int(acc["duration_minutes"]), "integer"),
            ("hasProcedureSteps", " | ".join(acc["steps"]), "string"),
        ],
        label=acc["label"]
    )

for fd in ext["feed_types"]:
    add_individual(
        fd["id"],
        ["Jenis_Pakan"],
        data_props=[("hasFeedingSchedule", fd["feeding_schedule"], "string")],
        label=fd["label"]
    )

# Symptoms (Visual + Behavioral Awam + Physical Injury)
symptoms = [
    ("Gejala_Bintik_Putih_Garam", "Bintik putih halus seperti taburan garam di kulit dan sirip"),
    ("Gejala_Sirip_Robek_Membusuk", "Sirip geripis, membusuk, dan memutih di bagian ujung"),
    ("Gejala_Kapas_Putih_Tubuh", "Tumbuh serabut putih menyerupai kapas pada kulit/mulut/luka"),
    ("Gejala_Sisik_Nanas_Perut_Bengkak", "Sisik mengembang seperti buah nanas disertai perut membengkak"),
    ("Gejala_Insang_Merah_Megap", "Ikan megap-megap di permukaan air dengan insang kemerahan"),
    ("Gejala_Tubuh_Berlendir_Garis_Merah", "Lendir berlebih, bintik keemasan berdebu, atau guratan merah"),
    ("Gejala_Luka_Lecet_Sisik_Lepas", "Luka lecet berdarah / sisik lepas akibat benturan atau gigitan (tanpa bintik/kapas)"),
    ("Gejala_Tidak_Nafsu_Makan", "Ikan tidak nafsu makan / mogok makan / memuntahkan pakan"),
    ("Gejala_Lesu_Bersembunyi_Pojok", "Ikan lesu, diam di dasar, atau terus bersembunyi di pojok"),
    ("Gejala_Gesek_Badan_Ke_Dekorasi", "Ikan sering menggesekkan badan ke batu, kayu, atau kaca (flashing)"),
]
for s_id, lbl in symptoms:
    add_individual(s_id, ["Gejala_Klinis"], label=lbl)

# Non-disease causes & Mitigations (Task 4)
non_disease_causes = [
    ("Stres_Amonia_New_Tank", "Stres & Keracunan Amonia / Nitrit (Air Belum Matang / Kotoran Menumpuk)"),
    ("Stres_Suhu_Dingin_AC", "Stres Hipotermia / Suhu Air Terlalu Dingin Akibat Ruangan Ber-AC"),
    ("Stres_Bullying_Teritorial", "Stres Sosial / Terintimidasi Ikan Lain yang Agresif atau Lebih Besar"),
    ("Stres_Klorin_Air_Baru", "Iritasi Insang Akibat Kaporit / Klorin pada Air PDAM Langsung"),
]
for c_id, lbl in non_disease_causes:
    add_individual(c_id, ["Penyebab_Non_Penyakit"], label=lbl)

mitigations = [
    ("Mitigasi_Water_Change_Bakteri_Starter", "Ganti air 30-50% dengan air endapan, sedot kotoran dasar, puasa pakan 24 jam, & tuang bakteri starter"),
    ("Mitigasi_Pasang_Heater_Stabilkan_Suhu", "Pasang heater akuarium (set 26-27°C) atau jauhkan tangki dari hembusan AC langsung"),
    ("Mitigasi_Pisahkan_Ikan_Agresif_Tambah_Shelter", "Pisahkan ikan agresif menggunakan sekat/tangki lain & tambahkan goa/tanaman pelindung"),
    ("Mitigasi_Netralisir_Klorin_Endapkan_Air", "Segera tambahkan water conditioner anti-klorin dan pasang aerator kencang"),
]
for m_id, lbl in mitigations:
    add_individual(m_id, ["Tindakan_Mitigasi"], label=lbl)

# Medications & Diseases (including Physical Injury)
medications = [
    ("Obat_Copper_Sulfate_Ich", ["Obat_Berbahan_Tembaga"], "Obat Anti-Parasit Berbahan Copper Sulfate (Tembaga)"),
    ("Obat_Malachite_Green_CopperMix", ["Obat_Berbahan_Tembaga"], "Obat Jamur & Parasit Campuran Tembaga"),
    ("Obat_Methylene_Blue_NonCopper", ["Obat_Non_Tembaga"], "Methylene Blue Murni (Bebas Tembaga / Aman Udang)"),
    ("Obat_Acriflavine_Antibakteri", ["Obat_Non_Tembaga"], "Acriflavine HCl Antibakteri (Bebas Tembaga)"),
    ("Obat_Garam_Ikan_dan_Metronidazole", ["Obat_Non_Tembaga"], "Terapi Garam Ikan & Metronidazole"),
    ("Obat_Water_Conditioner_Bakteri_Starter", ["Obat_Non_Tembaga"], "Water Conditioner Pengikat Amonia & Bakteri Starter"),
]
for m_id, m_cls, lbl in medications:
    add_individual(m_id, m_cls, label=lbl)

diseases = [
    ("Penyakit_Ich_White_Spot", ["Penyakit_Ikan"], "Penyakit Ich / White Spot (Ichthyophthirius multifiliis)",
     [("hasCharacteristicSymptom", "Gejala_Bintik_Putih_Garam"),
      ("treatedWith", "Obat_Copper_Sulfate_Ich"),
      ("treatedWith", "Obat_Methylene_Blue_NonCopper")]),
    ("Penyakit_Fin_Rot_Bakteri", ["Penyakit_Ikan"], "Busuk Sirip / Fin Rot (Infeksi Bakteri Aeromonas/Pseudomonas)",
     [("hasCharacteristicSymptom", "Gejala_Sirip_Robek_Membusuk"),
      ("treatedWith", "Obat_Acriflavine_Antibakteri")]),
    ("Penyakit_Saprolegnia_Jamur", ["Penyakit_Ikan"], "Infeksi Jamur Kapas (Saprolegniasis)",
     [("hasCharacteristicSymptom", "Gejala_Kapas_Putih_Tubuh"),
      ("treatedWith", "Obat_Malachite_Green_CopperMix"),
      ("treatedWith", "Obat_Methylene_Blue_NonCopper")]),
    ("Penyakit_Dropsy_Infeksi_Internal", ["Penyakit_Ikan"], "Dropsy / Sisik Nanas (Infeksi Bakteri Internal & Ginjal)",
     [("hasCharacteristicSymptom", "Gejala_Sisik_Nanas_Perut_Bengkak"),
      ("treatedWith", "Obat_Garam_Ikan_dan_Metronidazole")]),
    ("Penyakit_Keracunan_Amonia_Nitrit", ["Penyakit_Ikan"], "Keracunan Amonia / Nitrit (New Tank Syndrome)",
     [("hasCharacteristicSymptom", "Gejala_Insang_Merah_Megap"),
      ("treatedWith", "Obat_Water_Conditioner_Bakteri_Starter")]),
    ("Penyakit_Velvet_Oodinium", ["Penyakit_Ikan"], "Penyakit Velvet / Karat Emas (Piscinoodinium)",
     [("hasCharacteristicSymptom", "Gejala_Tubuh_Berlendir_Garis_Merah"),
      ("treatedWith", "Obat_Copper_Sulfate_Ich")]),
    ("Kondisi_Luka_Fisik_Mekanis", ["Luka_Fisik_Mekanis"], "Luka Fisik Mekanis / Sirip Robek Akibat Benturan atau Perkelahian",
     [("hasCharacteristicSymptom", "Gejala_Luka_Lecet_Sisik_Lepas"),
      ("treatedWith", "Obat_Acriflavine_Antibakteri")]),
]
for d_id, d_cls, lbl, o_props in diseases:
    add_individual(d_id, d_cls, obj_props=o_props, label=lbl)

for tp in ext["task5_treatments"]:
    add_individual(tp["id"], ["Alur_Pengobatan_Bertahap"], label=tp["label"])

alerts = [
    ("Alert_Predation_Risk", ["Predation_Risk"], "PERINGATAN PREDASI: Ikan predator digabung dengan ikan kecil dalam satu tangki"),
    ("Alert_Aggression_Incompatibility", ["Predation_Risk"], "PERINGATAN AGRESI: Terdeteksi ikan agresif/teritorial bersama ikan damai"),
    ("Alert_Undersized_Tank", ["Overstocking_Warning"], "Kapasitas akuarium terlalu kecil untuk ukuran ikan saat ini"),
    ("Alert_Future_Tank_Upgrade", ["Overstocking_Warning"], "Akuarium cukup untuk ukuran saat ini, namun perlu rencana upgrade saat ikan dewasa"),
    ("Alert_Footprint_Too_Narrow", ["Overstocking_Warning"], "Panjang atau lebar dasar akuarium terlalu sempit bagi ruang renang ikan"),
    ("Alert_Future_Predation_Risk", ["Predation_Risk"], "Risiko predasi jangka panjang saat ikan predator tumbuh mencapai ukuran dewasa"),
    ("Alert_Filter_Overload_Bioload", ["Overstocking_Warning"], "PERINGATAN OVERSTOCKING / FILTER: Total beban bioload melebihi kapasitas filtrasi"),
    ("Alert_PH_Hardscape_Conflict", ["PH_Conflict_Alert"], "KONFLIK PARAMETER pH: Hardscape bertentangan dengan toleransi pH ikan"),
    ("Alert_Temperature_Mismatch", ["PH_Conflict_Alert"], "KONFLIK SUHU AIR: Rentang suhu ideal antar-penghuni tidak beririsan"),
    ("Alert_Copper_Toxicity_Contraindication", ["Copper_Toxicity_Alert"], "BAHAYA TOKSIKASI TEMBAGA: Tangki memiliki udang/keong sensitif tembaga"),
    ("Alert_Algae_Bloom_HighLight_NoCO2", ["Algae_Bloom"], "RISIKO LEDAKAN ALGA: Cahaya tinggi tanpa suplai CO2 / lampu menyala terlalu lama"),
    ("Alert_Nitrogen_Cycle_Toxicity", ["Ammonia_Spike"], "BAHAYA SIKLUS NITROGEN: Tangki baru belum cycling / air berkabut / bau amis"),
    ("Alert_Risiko_Klorin_Kaporit", ["Chlorine_Toxicity_Alert"], "BAHAYA KLORIN PDAM: Air PDAM langsung tanpa pengendapan/anti-klorin beracun bagi insang"),
    ("Alert_Suhu_Dingin_AC", ["Temperature_Alert"], "PERINGATAN SUHU DINGIN (RUANG AC): Ikan tropis hangat membutuhkan heater di ruangan ber-AC"),
    ("Alert_Suhu_Terlalu_Panas", ["Temperature_Alert"], "PERINGATAN SUHU PANAS / MATAHARI: Ikan air sejuk berisiko stres panas & ledakan alga"),
]
for a_id, a_cls, lbl in alerts:
    add_individual(a_id, a_cls, label=lbl)

# --- 7. POPULATE 5 BEGINNER DEMO SCENARIOS (TASK 1 - TASK 5) ---
# Demo Task 1: Beginner sets up 60L tank with PDAM Langsung, Karang Jahe, Discus + Neon Tetra, Ruang Ber-AC
add_individual(
    "Demo_Awam_Task1_Ekosistem_Ideal",
    ["Tangki_Akuarium"],
    obj_props=[
        ("hasInhabitant", "Symphysodon_discus"),
        ("hasInhabitant", "Paracheirodon_innesi"),
        ("hasFilter", "Filter_Internal_Powerhead"),
        ("hasHardscape", "Karang_Jahe_Crushed_Coral"),
        ("hasWaterSource", "Air_PDAM_Langsung"),
        ("hasRoomCondition", "Ruang_Ber_AC"),
        ("hasLighting", "Lampu_WRGB_High_50W"),
        ("hasCO2System", "Setup_Tanpa_CO2"),
    ],
    data_props=[
        ("hasTankVolumeL", 60.0, "float"),
        ("hasTotalBioload", 8, "integer"),
        ("hasLightHoursPerDay", 12, "integer"),
    ],
    label="Demo Awam Task 1: Setup Discus + Neon Tetra di 60L (Air PDAM Langsung, Karang Jahe, Ruang AC)"
)

# Demo Task 4: Beginner reports Guppy not eating in AC room + cloudy new tank
for el in rdf_root.findall(f"{{{OWL_NS}}}NamedIndividual"):
    about_uri = el.attrib.get(f"{{{RDF_NS}}}about")
    if about_uri == f"{NS}Poecilia_reticulata":
        ET.SubElement(el, f"{{{NS}}}hasSymptom", {f"{{{RDF_NS}}}resource": f"{NS}Gejala_Tidak_Nafsu_Makan"})
        ET.SubElement(el, f"{{{NS}}}hasSymptom", {f"{{{RDF_NS}}}resource": f"{NS}Gejala_Bintik_Putih_Garam"})
    elif about_uri == f"{NS}Betta_splendens":
        ET.SubElement(el, f"{{{NS}}}hasSymptom", {f"{{{RDF_NS}}}resource": f"{NS}Gejala_Luka_Lecet_Sisik_Lepas"})

add_individual(
    "Demo_Awam_Task4_Kendala_Mogok_Makan",
    ["Tangki_Akuarium"],
    obj_props=[
        ("hasInhabitant", "Poecilia_reticulata"),
        ("hasRoomCondition", "Ruang_Ber_AC"),
        ("hasWaterObservation", "Tangki_Baru_Kurang_14_Hari"),
        ("hasWaterObservation", "Air_Berkabut_Putih"),
        ("hasFilter", "Filter_Sponge_Sederhana"),
    ],
    data_props=[
        ("hasTankVolumeL", 30.0, "float"),
        ("hasTotalBioload", 2, "integer"),
    ],
    label="Demo Awam Task 4: Guppy Mogok Makan di Tangki Baru Berkabut & Ruang AC"
)

# Demo Task 5: Beginner tank with White Spot Guppy + Manual Invertebrate Flag checked (without naming shrimp)
add_individual(
    "Demo_Awam_Task5_Pengobatan_Aman_Udang",
    ["Tangki_Akuarium"],
    obj_props=[
        ("hasInhabitant", "Poecilia_reticulata"),
        ("hasInhabitant", "Neocaridina_davidi"),
        ("hasFilter", "Filter_Sponge_Sederhana"),
    ],
    data_props=[
        ("hasTankVolumeL", 30.0, "float"),
        ("hasTotalBioload", 2, "integer"),
        ("hasManualInvertebrateFlag", True, "boolean"),
    ],
    label="Demo Awam Task 5: Pengobatan White Spot Guppy dengan Udang Hias (Blokir Tembaga)"
)

# --- 8. SWRL RULES BUILDER (25 RULES COVERING ALL 5 TASKS + AWAM PROXIES) ---
declared_vars = set()

def add_swrl_var(var_name):
    uri = f"{NS}{var_name}"
    if uri not in declared_vars:
        ET.SubElement(rdf_root, f"{{{SWRL_NS}}}Variable", {f"{{{RDF_NS}}}about": uri})
        declared_vars.add(uri)
    return uri

def create_class_atom(cls_name, var_name):
    atom = ET.Element(f"{{{SWRL_NS}}}ClassAtom")
    ET.SubElement(atom, f"{{{SWRL_NS}}}classPredicate", {f"{{{RDF_NS}}}resource": f"{NS}{cls_name}"})
    ET.SubElement(atom, f"{{{SWRL_NS}}}argument1", {f"{{{RDF_NS}}}resource": add_swrl_var(var_name)})
    return atom

def create_obj_prop_atom(prop_name, var1, ind_or_var2, is_var2=True):
    atom = ET.Element(f"{{{SWRL_NS}}}IndividualPropertyAtom")
    ET.SubElement(atom, f"{{{SWRL_NS}}}propertyPredicate", {f"{{{RDF_NS}}}resource": f"{NS}{prop_name}"})
    ET.SubElement(atom, f"{{{SWRL_NS}}}argument1", {f"{{{RDF_NS}}}resource": add_swrl_var(var1)})
    arg2_uri = add_swrl_var(ind_or_var2) if is_var2 else f"{NS}{ind_or_var2}"
    ET.SubElement(atom, f"{{{SWRL_NS}}}argument2", {f"{{{RDF_NS}}}resource": arg2_uri})
    return atom

def create_data_prop_atom(prop_name, var1, val_or_var2, is_var2=True, xsd_type=None):
    atom = ET.Element(f"{{{SWRL_NS}}}DatavaluedPropertyAtom")
    ET.SubElement(atom, f"{{{SWRL_NS}}}propertyPredicate", {f"{{{RDF_NS}}}resource": f"{NS}{prop_name}"})
    ET.SubElement(atom, f"{{{SWRL_NS}}}argument1", {f"{{{RDF_NS}}}resource": add_swrl_var(var1)})
    if is_var2:
        ET.SubElement(atom, f"{{{SWRL_NS}}}argument2", {f"{{{RDF_NS}}}resource": add_swrl_var(val_or_var2)})
    else:
        lit = ET.SubElement(atom, f"{{{SWRL_NS}}}argument2", {f"{{{RDF_NS}}}datatype": f"{XSD_NS}{xsd_type}"})
        if xsd_type == "boolean":
            lit.text = "true" if bool(val_or_var2) else "false"
        else:
            lit.text = str(val_or_var2)
    return atom

def create_diff_ind_atom(var1, var2):
    atom = ET.Element(f"{{{SWRL_NS}}}DifferentIndividualsAtom")
    ET.SubElement(atom, f"{{{SWRL_NS}}}argument1", {f"{{{RDF_NS}}}resource": add_swrl_var(var1)})
    ET.SubElement(atom, f"{{{SWRL_NS}}}argument2", {f"{{{RDF_NS}}}resource": add_swrl_var(var2)})
    return atom

def create_builtin_atom_safe(builtin_name, args):
    atom = ET.Element(f"{{{SWRL_NS}}}BuiltinAtom")
    ET.SubElement(atom, f"{{{SWRL_NS}}}builtin", {f"{{{RDF_NS}}}resource": f"{SWRLB_NS}{builtin_name}"})
    curr_parent = ET.SubElement(atom, f"{{{SWRL_NS}}}arguments")
    for idx, (kind, val, xsd_t) in enumerate(args):
        lst = ET.SubElement(curr_parent, f"{{{RDF_NS}}}List")
        if kind == "var":
            ET.SubElement(lst, f"{{{RDF_NS}}}first", {f"{{{RDF_NS}}}resource": add_swrl_var(val)})
        else:
            first_el = ET.SubElement(lst, f"{{{RDF_NS}}}first", {f"{{{RDF_NS}}}datatype": f"{XSD_NS}{xsd_t}"})
            first_el.text = str(val)
        if idx == len(args) - 1:
            ET.SubElement(lst, f"{{{RDF_NS}}}rest", {f"{{{RDF_NS}}}resource": f"{RDF_NS}nil"})
        else:
            curr_parent = ET.SubElement(lst, f"{{{RDF_NS}}}rest")
    return atom

def add_swrl_rule(rule_name, comment_text, body_atoms, head_atoms):
    imp = ET.SubElement(rdf_root, f"{{{SWRL_NS}}}Imp", {f"{{{RDF_NS}}}about": f"{NS}{rule_name}"})
    lbl = ET.SubElement(imp, f"{{{RDFS_NS}}}label")
    lbl.text = rule_name
    cmt = ET.SubElement(imp, f"{{{RDFS_NS}}}comment")
    cmt.text = comment_text
    body = ET.SubElement(imp, f"{{{SWRL_NS}}}body", {f"{{{RDF_NS}}}parseType": "Collection"})
    for a in body_atoms:
        body.append(a)
    head = ET.SubElement(imp, f"{{{SWRL_NS}}}head", {f"{{{RDF_NS}}}parseType": "Collection"})
    for a in head_atoms:
        head.append(a)

# === TASK 1 RULES: ECOSYSTEM SETUP, COMPATIBILITY & AWAM PROXIES ===
add_swrl_rule(
    "Rule_01_Predation_Risk",
    "[Task 1] Karnivora berukuran >= 2x biota lain dalam tangki sama memicu Alert_Predation_Risk.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_obj_prop_atom("hasInhabitant", "t", "b1"),
        create_obj_prop_atom("hasInhabitant", "t", "b2"),
        create_diff_ind_atom("b1", "b2"),
        create_data_prop_atom("hasDietType", "b1", "carnivore", is_var2=False, xsd_type="string"),
        create_data_prop_atom("hasMaxSizeCm", "b1", "s1"),
        create_data_prop_atom("hasMaxSizeCm", "b2", "s2"),
        create_builtin_atom_safe("multiply", [("var", "minPred", None), ("var", "s2", None), ("lit", "2.0", "float")]),
        create_builtin_atom_safe("greaterThanOrEqual", [("var", "s1", None), ("var", "minPred", None)]),
    ],
    [
        create_obj_prop_atom("preysOn", "b1", "b2"),
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Predation_Risk", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_02_Aggression_Incompatibility",
    "[Task 1] Biota agresif bersama biota damai memicu Alert_Aggression_Incompatibility.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_obj_prop_atom("hasInhabitant", "t", "b1"),
        create_obj_prop_atom("hasInhabitant", "t", "b2"),
        create_diff_ind_atom("b1", "b2"),
        create_data_prop_atom("hasTemperament", "b1", "aggressive", is_var2=False, xsd_type="string"),
        create_data_prop_atom("hasTemperament", "b2", "peaceful", is_var2=False, xsd_type="string"),
    ],
    [
        create_obj_prop_atom("incompatibleWith", "b1", "b2"),
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Aggression_Incompatibility", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_03_Undersized_Tank",
    "[Task 1] Volume tangki lebih kecil dari kebutuhan minimal spesies memicu Alert_Undersized_Tank.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_data_prop_atom("hasTankVolumeL", "t", "vol"),
        create_obj_prop_atom("hasInhabitant", "t", "b"),
        create_data_prop_atom("hasMinTankSizeL", "b", "minVol"),
        create_builtin_atom_safe("lessThan", [("var", "vol", None), ("var", "minVol", None)]),
    ],
    [
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Undersized_Tank", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_04_Bioload_Filter_Overload",
    "[Task 1] Total bioload melebihi daya filtrasi memicu Alert_Filter_Overload_Bioload.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_data_prop_atom("hasTotalBioload", "t", "bio"),
        create_obj_prop_atom("hasFilter", "t", "f"),
        create_data_prop_atom("hasFiltrationPower", "f", "pwr"),
        create_builtin_atom_safe("greaterThan", [("var", "bio", None), ("var", "pwr", None)]),
    ],
    [
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Filter_Overload_Bioload", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_05_Alkaline_Hardscape_Conflict",
    "[Task 1] Hardscape alkalin (karang jahe/batu seiryu) + ikan air asam (max_pH < 7.0) memicu Alert_PH_Hardscape_Conflict.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_obj_prop_atom("hasHardscape", "t", "h"),
        create_class_atom("Hardscape_Alkalin", "h"),
        create_obj_prop_atom("hasInhabitant", "t", "b"),
        create_data_prop_atom("hasMaxPH", "b", "maxPh"),
        create_builtin_atom_safe("lessThan", [("var", "maxPh", None), ("lit", "7.0", "float")]),
    ],
    [
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_PH_Hardscape_Conflict", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_06_Acidic_Hardscape_Conflict",
    "[Task 1] Hardscape asam (ketapang/kayu) + ikan air basa (min_pH > 7.2) memicu Alert_PH_Hardscape_Conflict.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_obj_prop_atom("hasHardscape", "t", "h"),
        create_class_atom("Hardscape_Asam", "h"),
        create_obj_prop_atom("hasInhabitant", "t", "b"),
        create_data_prop_atom("hasMinPH", "b", "minPh"),
        create_builtin_atom_safe("greaterThan", [("var", "minPh", None), ("lit", "7.2", "float")]),
    ],
    [
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_PH_Hardscape_Conflict", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_07_Temperature_Mismatch",
    "[Task 1] Rentang suhu ideal antar-penghuni tidak beririsan memicu Alert_Temperature_Mismatch.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_obj_prop_atom("hasInhabitant", "t", "b1"),
        create_obj_prop_atom("hasInhabitant", "t", "b2"),
        create_diff_ind_atom("b1", "b2"),
        create_data_prop_atom("hasMaxTempC", "b1", "maxT1"),
        create_data_prop_atom("hasMinTempC", "b2", "minT2"),
        create_builtin_atom_safe("lessThan", [("var", "maxT1", None), ("var", "minT2", None)]),
    ],
    [
        create_obj_prop_atom("incompatibleWith", "b1", "b2"),
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Temperature_Mismatch", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_08_Proxy_PDAM_Chlorine_Risk",
    "[Task 1 Proksi Awam] Air PDAM langsung memicu Alert_Risiko_Klorin_Kaporit dan merekomendasikan Obat_Anti_Klorin.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_obj_prop_atom("hasWaterSource", "t", "Air_PDAM_Langsung", is_var2=False),
    ],
    [
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Risiko_Klorin_Kaporit", is_var2=False),
        create_obj_prop_atom("recommendsEquipment", "t", "Obat_Anti_Klorin", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_09_Proxy_AC_Room_Cold_Risk",
    "[Task 1 Proksi Awam] Ruangan ber-AC dengan ikan tropis hangat (minTemp >= 24°C) memicu Alert_Suhu_Dingin_AC dan merekomendasikan Heater_Akuarium.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_obj_prop_atom("hasRoomCondition", "t", "Ruang_Ber_AC", is_var2=False),
        create_obj_prop_atom("hasInhabitant", "t", "b"),
        create_data_prop_atom("hasMinTempC", "b", "minT"),
        create_builtin_atom_safe("greaterThanOrEqual", [("var", "minT", None), ("lit", "24.0", "float")]),
    ],
    [
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Suhu_Dingin_AC", is_var2=False),
        create_obj_prop_atom("recommendsEquipment", "t", "Heater_Akuarium", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_10_Proxy_Hot_Sunlight_Risk",
    "[Task 1 Proksi Awam] Ruangan panas / kena sinar matahari dengan ikan air sejuk (maxTemp <= 25°C) memicu Alert_Suhu_Terlalu_Panas.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_obj_prop_atom("hasRoomCondition", "t", "Ruang_Panas_Matahari", is_var2=False),
        create_obj_prop_atom("hasInhabitant", "t", "b"),
        create_data_prop_atom("hasMaxTempC", "b", "maxT"),
        create_builtin_atom_safe("lessThanOrEqual", [("var", "maxT", None), ("lit", "25.0", "float")]),
    ],
    [
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Suhu_Terlalu_Panas", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_11_Algae_Bloom_HighLight_NoCO2",
    "[Task 1] Lampu High Light tanpa suplai CO2 memicu Alert_Algae_Bloom_HighLight_NoCO2.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_obj_prop_atom("hasLighting", "t", "l"),
        create_class_atom("Lampu_High_Light", "l"),
        create_obj_prop_atom("hasCO2System", "t", "c"),
        create_class_atom("Tanpa_CO2", "c"),
    ],
    [
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Algae_Bloom_HighLight_NoCO2", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_12_Algae_Bloom_LongLightHours",
    "[Task 1 Proksi Awam] Durasi lampu > 10 jam/hari memicu Alert_Algae_Bloom_HighLight_NoCO2.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_data_prop_atom("hasLightHoursPerDay", "t", "hrs"),
        create_builtin_atom_safe("greaterThan", [("var", "hrs", None), ("lit", "10", "integer")]),
    ],
    [
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Algae_Bloom_HighLight_NoCO2", is_var2=False),
    ]
)

# === TASK 2 RULES: ACCLIMATION PROTOCOL RECOMMENDATION ===
add_swrl_rule(
    "Rule_13A_Acclimation_Drip_HighSensitivity",
    "[Task 2] Biota dengan sensitivitas osmotik tinggi (udang/keong/Discus/Ramirezi/Cardinals) wajib Metode_Drip_Acclimation.",
    [
        create_class_atom("Biota_Akuarium", "b"),
        create_data_prop_atom("hasOsmoticSensitivity", "b", "high", is_var2=False, xsd_type="string"),
    ],
    [
        create_obj_prop_atom("recommendedAcclimation", "b", "Metode_Drip_Acclimation", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_13B_Acclimation_Floating_LowMedium",
    "[Task 2] Biota dengan sensitivitas osmotik rendah/sedang menggunakan Metode_Floating_Bag_Bertahap.",
    [
        create_class_atom("Biota_Akuarium", "b"),
        create_data_prop_atom("hasOsmoticSensitivity", "b", "low", is_var2=False, xsd_type="string"),
    ],
    [
        create_obj_prop_atom("recommendedAcclimation", "b", "Metode_Floating_Bag_Bertahap", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_13C_Acclimation_Floating_Medium",
    "[Task 2] Biota sensitivitas osmotik sedang menggunakan Metode_Floating_Bag_Bertahap (kecuali perjalanan > 2 jam).",
    [
        create_class_atom("Biota_Akuarium", "b"),
        create_data_prop_atom("hasOsmoticSensitivity", "b", "medium", is_var2=False, xsd_type="string"),
    ],
    [
        create_obj_prop_atom("recommendedAcclimation", "b", "Metode_Floating_Bag_Bertahap", is_var2=False),
    ]
)

# === TASK 3 RULES: FEED RECOMMENDATION (DIET + ZONE + SIZE) ===
add_swrl_rule(
    "Rule_14A_Feed_Micro_Floating",
    "[Task 3] Ikan omnivora/karnivora kecil (<= 6 cm) zona tengah/atas direkomendasikan Pelet_Micro_Apung.",
    [
        create_class_atom("Biota_Akuarium", "b"),
        create_data_prop_atom("hasDietType", "b", "omnivore", is_var2=False, xsd_type="string"),
        create_data_prop_atom("hasSwimmingZone", "b", "middle", is_var2=False, xsd_type="string"),
        create_data_prop_atom("hasMaxSizeCm", "b", "sz"),
        create_builtin_atom_safe("lessThanOrEqual", [("var", "sz", None), ("lit", "6.0", "float")]),
    ],
    [
        create_obj_prop_atom("recommendedFeed", "b", "Pelet_Micro_Apung", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_14B_Feed_Medium_Floating",
    "[Task 3] Ikan omnivora zona tengah/atas (> 6 cm) direkomendasikan Pelet_Sedang_Apung.",
    [
        create_class_atom("Biota_Akuarium", "b"),
        create_data_prop_atom("hasDietType", "b", "omnivore", is_var2=False, xsd_type="string"),
        create_data_prop_atom("hasSwimmingZone", "b", "middle", is_var2=False, xsd_type="string"),
        create_data_prop_atom("hasMaxSizeCm", "b", "sz"),
        create_builtin_atom_safe("greaterThan", [("var", "sz", None), ("lit", "6.0", "float")]),
    ],
    [
        create_obj_prop_atom("recommendedFeed", "b", "Pelet_Sedang_Apung", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_14C_Feed_Top_Omnivore",
    "[Task 3] Ikan omnivora zona atas (Guppy, Molly, Danio) direkomendasikan Pelet_Sedang_Apung / Micro.",
    [
        create_class_atom("Biota_Akuarium", "b"),
        create_data_prop_atom("hasDietType", "b", "omnivore", is_var2=False, xsd_type="string"),
        create_data_prop_atom("hasSwimmingZone", "b", "top", is_var2=False, xsd_type="string"),
    ],
    [
        create_obj_prop_atom("recommendedFeed", "b", "Pelet_Sedang_Apung", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_14D_Feed_Predator_HighProtein",
    "[Task 3] Ikan karnivora predator (> 12 cm) direkomendasikan Pakan_Predator_Tinggi_Protein.",
    [
        create_class_atom("Biota_Akuarium", "b"),
        create_data_prop_atom("hasDietType", "b", "carnivore", is_var2=False, xsd_type="string"),
        create_data_prop_atom("hasMaxSizeCm", "b", "sz"),
        create_builtin_atom_safe("greaterThan", [("var", "sz", None), ("lit", "12.0", "float")]),
    ],
    [
        create_obj_prop_atom("recommendedFeed", "b", "Pakan_Predator_Tinggi_Protein", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_14E_Feed_Herbivore_Bottom_Wafer",
    "[Task 3] Biota herbivora dasar (Pleco, Otocinclus, SAE, Keong) direkomendasikan Wafer_Tenggelam_Herbivora.",
    [
        create_class_atom("Biota_Akuarium", "b"),
        create_data_prop_atom("hasDietType", "b", "herbivore", is_var2=False, xsd_type="string"),
        create_data_prop_atom("hasSwimmingZone", "b", "bottom", is_var2=False, xsd_type="string"),
    ],
    [
        create_obj_prop_atom("recommendedFeed", "b", "Wafer_Tenggelam_Herbivora", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_14F_Feed_Omnivore_Bottom_Sinking",
    "[Task 3] Biota omnivora dasar (Corydoras, Loach, Udang) direkomendasikan Pelet_Tenggelam_Omnivora.",
    [
        create_class_atom("Biota_Akuarium", "b"),
        create_data_prop_atom("hasDietType", "b", "omnivore", is_var2=False, xsd_type="string"),
        create_data_prop_atom("hasSwimmingZone", "b", "bottom", is_var2=False, xsd_type="string"),
    ],
    [
        create_obj_prop_atom("recommendedFeed", "b", "Pelet_Tenggelam_Omnivora", is_var2=False),
    ]
)

# === TASK 4 RULES: BEGINNER TROUBLESHOOTING & NON-DISEASE MITIGATION ===
add_swrl_rule(
    "Rule_15A_Task4_NewTank_Ammonia_Proxy",
    "[Task 4 Proksi Awam] Tangki baru < 14 hari memicu Alert_Nitrogen_Cycle_Toxicity & Mitigasi_Water_Change_Bakteri_Starter.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_obj_prop_atom("hasWaterObservation", "t", "Tangki_Baru_Kurang_14_Hari", is_var2=False),
    ],
    [
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Nitrogen_Cycle_Toxicity", is_var2=False),
        create_obj_prop_atom("mitigatedBy", "t", "Mitigasi_Water_Change_Bakteri_Starter", is_var2=False),
        create_obj_prop_atom("recommendsEquipment", "t", "Bakteri_Starter", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_15B_Task4_CloudyWater_LossOfAppetite",
    "[Task 4] Ikan mogok makan + air berkabut putih/bau amis -> diagnosa Stres_Amonia_New_Tank.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_obj_prop_atom("hasWaterObservation", "t", "Air_Berkabut_Putih", is_var2=False),
        create_obj_prop_atom("hasInhabitant", "t", "b"),
        create_obj_prop_atom("hasSymptom", "b", "Gejala_Tidak_Nafsu_Makan", is_var2=False),
    ],
    [
        create_obj_prop_atom("causedBy", "b", "Stres_Amonia_New_Tank", is_var2=False),
        create_obj_prop_atom("mitigatedBy", "t", "Mitigasi_Water_Change_Bakteri_Starter", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_15C_Task4_ColdAC_LossOfAppetite",
    "[Task 4] Ikan mogok makan di ruangan ber-AC -> diagnosa Stres_Suhu_Dingin_AC & mitigasi pasang heater.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_obj_prop_atom("hasRoomCondition", "t", "Ruang_Ber_AC", is_var2=False),
        create_obj_prop_atom("hasInhabitant", "t", "b"),
        create_obj_prop_atom("hasSymptom", "b", "Gejala_Tidak_Nafsu_Makan", is_var2=False),
    ],
    [
        create_obj_prop_atom("causedBy", "b", "Stres_Suhu_Dingin_AC", is_var2=False),
        create_obj_prop_atom("mitigatedBy", "t", "Mitigasi_Pasang_Heater_Stabilkan_Suhu", is_var2=False),
    ]
)

# === TASK 5 RULES: DISEASE/INJURY DIAGNOSIS & COPPER CONTRAINDICATION ===
add_swrl_rule(
    "Rule_16_Symptom_To_Diagnosis",
    "[Task 5] Gejala klinis pada biota dicocokkan ke Penyakit_Ikan atau Luka_Fisik_Mekanis.",
    [
        create_class_atom("Biota_Akuarium", "b"),
        create_obj_prop_atom("hasSymptom", "b", "s"),
        create_class_atom("Penyakit_Ikan", "d"),
        create_obj_prop_atom("hasCharacteristicSymptom", "d", "s"),
    ],
    [
        create_obj_prop_atom("diagnosedWith", "b", "d"),
    ]
)

add_swrl_rule(
    "Rule_17_Diagnosis_To_Medication",
    "[Task 5] Penyakit/luka yang terdiagnosis menurunkan kandidat obat (treatedWith).",
    [
        create_obj_prop_atom("diagnosedWith", "b", "d"),
        create_obj_prop_atom("treatedWith", "d", "m"),
    ],
    [
        create_obj_prop_atom("recommendedTreatment", "b", "m"),
    ]
)

add_swrl_rule(
    "Rule_18A_Copper_Block_By_Invertebrate_Taxon",
    "[Task 5] Jika tangki memiliki biota sensitif tembaga (udang/keong), blokir Obat_Berbahan_Tembaga.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_obj_prop_atom("hasInhabitant", "t", "b1"),
        create_obj_prop_atom("recommendedTreatment", "b1", "m"),
        create_class_atom("Obat_Berbahan_Tembaga", "m"),
        create_obj_prop_atom("hasInhabitant", "t", "b2"),
        create_data_prop_atom("hasCopperSensitivity", "b2", True, is_var2=False, xsd_type="boolean"),
    ],
    [
        create_obj_prop_atom("contraindicatedWith", "m", "b2"),
        create_obj_prop_atom("blockedMedicationInTank", "t", "m"),
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Copper_Toxicity_Contraindication", is_var2=False),
        create_obj_prop_atom("hasTreatmentProtocol", "b1", "Protokol_Terapi_Aman_NonTembaga", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_18B_Copper_Block_By_Manual_Awam_Flag",
    "[Task 5 Proksi Awam] Jika pemula mencentang ada udang/keong di tangki (hasManualInvertebrateFlag=true), blokir Obat_Berbahan_Tembaga.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_data_prop_atom("hasManualInvertebrateFlag", "t", True, is_var2=False, xsd_type="boolean"),
        create_obj_prop_atom("hasInhabitant", "t", "b1"),
        create_obj_prop_atom("recommendedTreatment", "b1", "m"),
        create_class_atom("Obat_Berbahan_Tembaga", "m"),
    ],
    [
        create_obj_prop_atom("blockedMedicationInTank", "t", "m"),
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Copper_Toxicity_Contraindication", is_var2=False),
        create_obj_prop_atom("hasTreatmentProtocol", "b1", "Protokol_Terapi_Aman_NonTembaga", is_var2=False),
    ]
)

add_swrl_rule(
    "Rule_03B_Footprint_Length_Check",
    "[Task 1 v3] Panjang dasar tangki lebih kecil dari panjang renang minimal spesies dewasa memicu Alert_Footprint_Too_Narrow.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_data_prop_atom("hasTankLengthCm", "t", "tLen"),
        create_obj_prop_atom("hasInhabitant", "t", "b"),
        create_data_prop_atom("hasMinLengthAdultCm", "b", "minLen"),
        create_builtin_atom_safe("lessThan", [("var", "tLen", None), ("var", "minLen", None)]),
    ],
    [
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Footprint_Too_Narrow", is_var2=False),
    ]
)

raw_xml = ET.tostring(rdf_root, encoding="utf-8")
pretty_xml = minidom.parseString(raw_xml).toprettyxml(indent="  ", encoding="utf-8")
with open("aquarium_kbr_v3.owl", "wb") as f:
    f.write(pretty_xml)

print("[SUKSES] Build v3 selesai! File aquarium_kbr_v3.owl berhasil dibangkitkan.")
