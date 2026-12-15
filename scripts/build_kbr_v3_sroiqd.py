import json
import os
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.dom import minidom
import pandas as pd

# ==============================================================================
# REVISI TAHAP 2 -> v3.1: ONTOLOGI SROIQ(D) & ATURAN SWRL (aquarium_kbr_v3.owl)
# Cakupan:
#   1. Ekspresivitas Penuh OWL 2 DL / SROIQ(D):
#      - S: AllDisjointClasses, unionOf, intersectionOf, complementOf, TransitiveProperty
#      - R: propertyChainAxiom (3 chain), AsymmetricProperty, IrreflexiveProperty, SymmetricProperty
#      - O: owl:oneOf (Nominal Enumerations) & owl:hasValue (boolean)
#      - I: owl:inverseOf (3 pasangan inverse object property)
#      - Q: owl:minQualifiedCardinality & owl:qualifiedCardinality
#      - (D): Datatype facet restrictions (xsd:minInclusive, xsd:maxInclusive, xsd:minExclusive, xsd:maxExclusive)
#   2. 31 Aturan SWRL (mencakup 5 Task Final + Dual-Horizon Growth Stage + Footprint)
#   3. Kompatibel penuh dengan Protege & Owlready2 + Pellet 2.3.1 (bebas bug N-Triples)
# ==============================================================================

SCRIPT_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()


def _resolve_input_file(filename: str) -> Path:
    candidates = [
        Path(filename),
        SCRIPT_DIR / filename,
        SCRIPT_DIR.parent / "data" / filename,
        SCRIPT_DIR.parent / filename,
        SCRIPT_DIR.parent.parent / "knowledge" / filename,
        SCRIPT_DIR.parent.parent / filename,
    ]
    for p in candidates:
        if p.exists():
            return p.resolve()
    raise FileNotFoundError(f"File input '{filename}' tidak ditemukan di lokasi mana pun: {[str(c) for c in candidates]}")


df_abox = pd.read_csv(_resolve_input_file("abox_species_curated_v3.csv"))
try:
    df_master = pd.read_csv(_resolve_input_file("ikan_air_tawar_master.csv"))
except FileNotFoundError:
    df_master = df_abox
with open(_resolve_input_file("knowledge_extensions_v2.json"), "r", encoding="utf-8") as f:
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
comment.text = (
    "Knowledge Base Reasoning (Team 7) v3.1 - SROIQ(D) Expressive Ontology & "
    "Dual-Horizon Growth Stage + Ecological Footprint Freshwater Aquarium Expert System "
    "(5 Final Tasks + Qualitative Proxies + 31 SWRL Rules)"
)


# ==============================================================================
# HELPER BUILDERS (OWL 2 DL / SROIQ(D) & SWRL)
# ==============================================================================

def add_class(class_name, parent_name=None):
    cls = ET.SubElement(rdf_root, f"{{{OWL_NS}}}Class", {f"{{{RDF_NS}}}about": f"{NS}{class_name}"})
    if parent_name:
        ET.SubElement(cls, f"{{{RDFS_NS}}}subClassOf", {f"{{{RDF_NS}}}resource": f"{NS}{parent_name}"})
    return cls


def add_disjoint_classes(class_names):
    all_disj = ET.SubElement(rdf_root, f"{{{OWL_NS}}}AllDisjointClasses")
    members = ET.SubElement(all_disj, f"{{{OWL_NS}}}members", {f"{{{RDF_NS}}}parseType": "Collection"})
    for cname in class_names:
        ET.SubElement(members, f"{{{OWL_NS}}}Class", {f"{{{RDF_NS}}}about": f"{NS}{cname}"})


def add_object_property(
    prop_name,
    domain_name=None,
    range_name=None,
    characteristics=None,  # e.g., ["TransitiveProperty", "AsymmetricProperty", "IrreflexiveProperty", "SymmetricProperty"]
    inverse_of=None,
    property_chain=None,   # e.g., ["hasInhabitant", "preysOn"]
):
    prop = ET.SubElement(rdf_root, f"{{{OWL_NS}}}ObjectProperty", {f"{{{RDF_NS}}}about": f"{NS}{prop_name}"})
    for char_type in (characteristics or []):
        ET.SubElement(prop, f"{{{RDF_NS}}}type", {f"{{{RDF_NS}}}resource": f"{OWL_NS}{char_type}"})
    if domain_name:
        ET.SubElement(prop, f"{{{RDFS_NS}}}domain", {f"{{{RDF_NS}}}resource": f"{NS}{domain_name}"})
    if range_name:
        ET.SubElement(prop, f"{{{RDFS_NS}}}range", {f"{{{RDF_NS}}}resource": f"{NS}{range_name}"})
    if inverse_of:
        ET.SubElement(prop, f"{{{OWL_NS}}}inverseOf", {f"{{{RDF_NS}}}resource": f"{NS}{inverse_of}"})
    if property_chain:
        chain_el = ET.SubElement(prop, f"{{{OWL_NS}}}propertyChainAxiom", {f"{{{RDF_NS}}}parseType": "Collection"})
        for p_item in property_chain:
            ET.SubElement(chain_el, f"{{{OWL_NS}}}ObjectProperty", {f"{{{RDF_NS}}}about": f"{NS}{p_item}"})
    return prop


def add_data_property(prop_name, domain_name, xsd_type, functional=False):
    prop = ET.SubElement(rdf_root, f"{{{OWL_NS}}}DatatypeProperty", {f"{{{RDF_NS}}}about": f"{NS}{prop_name}"})
    if functional:
        ET.SubElement(prop, f"{{{RDF_NS}}}type", {f"{{{RDF_NS}}}resource": f"{OWL_NS}FunctionalProperty"})
    ET.SubElement(prop, f"{{{RDFS_NS}}}domain", {f"{{{RDF_NS}}}resource": f"{NS}{domain_name}"})
    # Wajib memakai RDF_NS (rdf:resource) agar terbaca sebagai URI konsep oleh Owlready2 & Pellet
    ET.SubElement(prop, f"{{{RDFS_NS}}}range", {f"{{{RDF_NS}}}resource": f"{XSD_NS}{xsd_type}"})
    return prop


def add_has_value_restriction(target_class_el, prop_name, literal_val, xsd_type):
    # Catatan: gunakan hanya untuk boolean/numeric (hindari xsd:string pada owl:hasValue demi kompatibilitas N-Triples Pellet 2.3.1)
    sub_el = ET.SubElement(target_class_el, f"{{{RDFS_NS}}}subClassOf")
    rest = ET.SubElement(sub_el, f"{{{OWL_NS}}}Restriction")
    ET.SubElement(rest, f"{{{OWL_NS}}}onProperty", {f"{{{RDF_NS}}}resource": f"{NS}{prop_name}"})
    hv = ET.SubElement(rest, f"{{{OWL_NS}}}hasValue", {f"{{{RDF_NS}}}datatype": f"{XSD_NS}{xsd_type}"})
    hv.text = str(literal_val)


def add_defined_has_value_class(class_name, parent_name, prop_name, literal_val, xsd_type):
    cls = add_class(class_name, parent_name)
    eq = ET.SubElement(cls, f"{{{OWL_NS}}}equivalentClass")
    owl_cls = ET.SubElement(eq, f"{{{OWL_NS}}}Class")
    inter = ET.SubElement(owl_cls, f"{{{OWL_NS}}}intersectionOf", {f"{{{RDF_NS}}}parseType": "Collection"})
    ET.SubElement(inter, f"{{{OWL_NS}}}Class", {f"{{{RDF_NS}}}about": f"{NS}{parent_name}"})
    rest = ET.SubElement(inter, f"{{{OWL_NS}}}Restriction")
    ET.SubElement(rest, f"{{{OWL_NS}}}onProperty", {f"{{{RDF_NS}}}resource": f"{NS}{prop_name}"})
    hv = ET.SubElement(rest, f"{{{OWL_NS}}}hasValue", {f"{{{RDF_NS}}}datatype": f"{XSD_NS}{xsd_type}"})
    hv.text = str(literal_val)
    return cls


def add_defined_datatype_facet_class(class_name, parent_name, prop_name, xsd_type, facets):
    """
    Konstruktor (D) pada SROIQ(D):
    Mendefinisikan kelas ekuivalen berdasarkan batasan rentang nilai numerik (xsd:minInclusive,
    xsd:maxInclusive, xsd:minExclusive, xsd:maxExclusive) menggunakan owl:someValuesFrom + owl:withRestrictions.
    """
    cls = add_class(class_name, parent_name)
    eq = ET.SubElement(cls, f"{{{OWL_NS}}}equivalentClass")
    owl_cls = ET.SubElement(eq, f"{{{OWL_NS}}}Class")
    inter = ET.SubElement(owl_cls, f"{{{OWL_NS}}}intersectionOf", {f"{{{RDF_NS}}}parseType": "Collection"})
    ET.SubElement(inter, f"{{{OWL_NS}}}Class", {f"{{{RDF_NS}}}about": f"{NS}{parent_name}"})

    rest = ET.SubElement(inter, f"{{{OWL_NS}}}Restriction")
    ET.SubElement(rest, f"{{{OWL_NS}}}onProperty", {f"{{{RDF_NS}}}resource": f"{NS}{prop_name}"})
    some_from = ET.SubElement(rest, f"{{{OWL_NS}}}someValuesFrom")
    rdfs_dt = ET.SubElement(some_from, f"{{{RDFS_NS}}}Datatype")
    ET.SubElement(rdfs_dt, f"{{{OWL_NS}}}onDatatype", {f"{{{RDF_NS}}}resource": f"{XSD_NS}{xsd_type}"})
    with_rest = ET.SubElement(rdfs_dt, f"{{{OWL_NS}}}withRestrictions", {f"{{{RDF_NS}}}parseType": "Collection"})
    for facet_name, facet_val in facets:
        desc = ET.SubElement(with_rest, f"{{{RDF_NS}}}Description")
        f_el = ET.SubElement(desc, f"{{{XSD_NS}}}{facet_name}", {f"{{{RDF_NS}}}datatype": f"{XSD_NS}{xsd_type}"})
        f_el.text = str(facet_val)
    return cls


def add_defined_qualified_cardinality_class(
    class_name,
    parent_name,
    prop_name,
    filler_class_name,
    cardinality_type,  # "minQualifiedCardinality" | "maxQualifiedCardinality" | "qualifiedCardinality"
    card_value: int,
):
    """
    Konstruktor Q pada SROIQ(D):
    Mendefinisikan kelas ekuivalen berdasarkan kardinalitas berkualifikasi pada relasi objek.
    """
    cls = add_class(class_name, parent_name)
    eq = ET.SubElement(cls, f"{{{OWL_NS}}}equivalentClass")
    owl_cls = ET.SubElement(eq, f"{{{OWL_NS}}}Class")
    inter = ET.SubElement(owl_cls, f"{{{OWL_NS}}}intersectionOf", {f"{{{RDF_NS}}}parseType": "Collection"})
    ET.SubElement(inter, f"{{{OWL_NS}}}Class", {f"{{{RDF_NS}}}about": f"{NS}{parent_name}"})

    rest = ET.SubElement(inter, f"{{{OWL_NS}}}Restriction")
    ET.SubElement(rest, f"{{{OWL_NS}}}onProperty", {f"{{{RDF_NS}}}resource": f"{NS}{prop_name}"})
    c_el = ET.SubElement(rest, f"{{{OWL_NS}}}{cardinality_type}", {f"{{{RDF_NS}}}datatype": f"{XSD_NS}nonNegativeInteger"})
    c_el.text = str(int(card_value))
    ET.SubElement(rest, f"{{{OWL_NS}}}onClass", {f"{{{RDF_NS}}}resource": f"{NS}{filler_class_name}"})
    return cls


def add_defined_union_class(class_name, parent_name, member_classes):
    """Konstruktor Boolean Union (U) pada SROIQ(D)."""
    cls = add_class(class_name, parent_name)
    eq = ET.SubElement(cls, f"{{{OWL_NS}}}equivalentClass")
    owl_cls = ET.SubElement(eq, f"{{{OWL_NS}}}Class")
    union_el = ET.SubElement(owl_cls, f"{{{OWL_NS}}}unionOf", {f"{{{RDF_NS}}}parseType": "Collection"})
    for m in member_classes:
        ET.SubElement(union_el, f"{{{OWL_NS}}}Class", {f"{{{RDF_NS}}}about": f"{NS}{m}"})
    return cls


def add_defined_complement_class(class_name, parent_name, excluded_class_name):
    """Konstruktor Boolean Negation / Complement (C) pada SROIQ(D)."""
    cls = add_class(class_name, parent_name)
    eq = ET.SubElement(cls, f"{{{OWL_NS}}}equivalentClass")
    owl_cls = ET.SubElement(eq, f"{{{OWL_NS}}}Class")
    inter = ET.SubElement(owl_cls, f"{{{OWL_NS}}}intersectionOf", {f"{{{RDF_NS}}}parseType": "Collection"})
    ET.SubElement(inter, f"{{{OWL_NS}}}Class", {f"{{{RDF_NS}}}about": f"{NS}{parent_name}"})
    comp_cls = ET.SubElement(inter, f"{{{OWL_NS}}}Class")
    ET.SubElement(comp_cls, f"{{{OWL_NS}}}complementOf", {f"{{{RDF_NS}}}resource": f"{NS}{excluded_class_name}"})
    return cls


def add_nominal_enumeration_class(class_name, parent_name, individual_names):
    """Konstruktor O (Nominals / owl:oneOf) pada SROIQ(D)."""
    cls = add_class(class_name, parent_name)
    eq = ET.SubElement(cls, f"{{{OWL_NS}}}equivalentClass")
    owl_cls = ET.SubElement(eq, f"{{{OWL_NS}}}Class")
    one_of = ET.SubElement(owl_cls, f"{{{OWL_NS}}}oneOf", {f"{{{RDF_NS}}}parseType": "Collection"})
    for ind_n in individual_names:
        ET.SubElement(one_of, f"{{{OWL_NS}}}NamedIndividual", {f"{{{RDF_NS}}}about": f"{NS}{ind_n}"})
    return cls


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


# ==============================================================================
# 1. DOMAIN TBOX HIERARCHY & DISJOINTNESS AXIOMS (SROIQ(D))
# ==============================================================================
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

# Aksiom Disjointness (owl:AllDisjointClasses) untuk mencegah ambiguitas klasifikasi
add_disjoint_classes(["Biota_Akuarium", "Tangki_Akuarium", "Infrastruktur_Tangki", "Hardscape_dan_Substrat", "Parameter_Air", "Penyakit_dan_Obat"])
add_disjoint_classes(["Hardscape_Alkalin", "Hardscape_Asam", "Hardscape_Netral"])
add_disjoint_classes(["Lampu_Low_Light", "Lampu_Medium_Light", "Lampu_High_Light"])
add_disjoint_classes(["Tanpa_CO2", "CO2_DIY", "CO2_Tabung_Pressurized"])
add_disjoint_classes(["Obat_Berbahan_Tembaga", "Obat_Non_Tembaga"])
add_disjoint_classes(["Sumber_Air", "Kondisi_Ruangan", "Observasi_Kondisi_Air"])


# ==============================================================================
# 2. OBJECT PROPERTIES & RBOX AXIOMS (S, R, I pada SROIQ(D))
# ==============================================================================
# Relasi dasar & RBox karakteristik (Transitive, Asymmetric, Irreflexive, Symmetric, Inverse, PropertyChain)
add_object_property("hasInhabitant", "Tangki_Akuarium", "Biota_Akuarium")
add_object_property("isInhabitantOf", "Biota_Akuarium", "Tangki_Akuarium", inverse_of="hasInhabitant")

add_object_property("hasFilter", "Tangki_Akuarium", "Sistem_Filtrasi")
add_object_property("hasLighting", "Tangki_Akuarium", "Pencahayaan")
add_object_property("hasCO2System", "Tangki_Akuarium", "Sistem_CO2")
add_object_property("hasHardscape", "Tangki_Akuarium", "Hardscape_dan_Substrat")
add_object_property("hasWaterSource", "Tangki_Akuarium", "Sumber_Air")
add_object_property("hasRoomCondition", "Tangki_Akuarium", "Kondisi_Ruangan")
add_object_property("hasWaterObservation", "Tangki_Akuarium", "Observasi_Kondisi_Air")
add_object_property("hasSupportingEquipment", "Tangki_Akuarium", "Perangkat_Pendukung")
add_object_property("hasDecor", "Tangki_Akuarium", "Dekorasi_Pelindung")
add_object_property("recommendsEquipment", "Tangki_Akuarium", "Perangkat_Pendukung")

add_object_property("recommendedAcclimation", "Biota_Akuarium", "Protokol_Aklimatisasi")
add_object_property("recommendedFeed", "Biota_Akuarium", "Jenis_Pakan")
add_object_property("hasSymptom", "Biota_Akuarium", "Gejala_Klinis")
add_object_property("hasCharacteristicSymptom", "Penyakit_Ikan", "Gejala_Klinis")
add_object_property("diagnosedWith", "Biota_Akuarium", "Penyakit_Ikan")
add_object_property("causedBy", "Biota_Akuarium", "Penyebab_Non_Penyakit")
add_object_property("mitigatedBy", "Tangki_Akuarium", "Tindakan_Mitigasi")
add_object_property("treatedWith", "Penyakit_Ikan", "Obat_Akuarium")

add_object_property("recommendedTreatment", "Biota_Akuarium", "Obat_Akuarium")
add_object_property("isRecommendedTreatmentFor", "Obat_Akuarium", "Biota_Akuarium", inverse_of="recommendedTreatment")

add_object_property("hasTreatmentProtocol", "Biota_Akuarium", "Alur_Pengobatan_Bertahap")
add_object_property("contraindicatedWith", "Obat_Akuarium", "Biota_Akuarium")

add_object_property("blockedMedicationInTank", "Tangki_Akuarium", "Obat_Akuarium")
add_object_property("isBlockedMedicationIn", "Obat_Akuarium", "Tangki_Akuarium", inverse_of="blockedMedicationInTank")

# Relasi interaksi ekologis dengan karakteristik RBox yang valid OWL 2 DL:
# - preysOn: simple role (AsymmetricProperty & IrreflexiveProperty, TANPA TransitiveProperty agar sah sebagai simple role)
add_object_property(
    "preysOn",
    "Biota_Akuarium",
    "Biota_Akuarium",
    characteristics=["AsymmetricProperty", "IrreflexiveProperty"],
)
# - memicuDampakBerantai: TransitiveProperty (S) terpisah untuk rantai risiko kualitas air
add_object_property(
    "memicuDampakBerantai",
    None,
    None,
    characteristics=["TransitiveProperty"],
)
# - incompatibleWith: SymmetricProperty & IrreflexiveProperty (R)
add_object_property(
    "incompatibleWith",
    "Biota_Akuarium",
    "Biota_Akuarium",
    characteristics=["SymmetricProperty", "IrreflexiveProperty"],
)

# Property Chains (R pada SROIQ(D)): menurunkan relasi tingkat tangki secara otomatis dari relasi penghuni
add_object_property(
    "hasPredationVictimInTank",
    "Tangki_Akuarium",
    "Biota_Akuarium",
    property_chain=["hasInhabitant", "preysOn"],
)
add_object_property(
    "requiresTankMedication",
    "Tangki_Akuarium",
    "Obat_Akuarium",
    property_chain=["hasInhabitant", "recommendedTreatment"],
)
add_object_property(
    "hasTankDiagnosedDisease",
    "Tangki_Akuarium",
    "Penyakit_Ikan",
    property_chain=["hasInhabitant", "diagnosedWith"],
)

add_object_property("triggersAnomaly", "Tangki_Akuarium", "Anomali_Ekosistem")


# ==============================================================================
# 3. DATA PROPERTIES (D pada SROIQ(D))
# ==============================================================================
data_properties = [
    ("hasCommonNameID", "Biota_Akuarium", "string", True),
    ("hasAuthorship", "Biota_Akuarium", "string", True),
    ("hasDietType", "Biota_Akuarium", "string", True),
    ("hasTemperament", "Biota_Akuarium", "string", True),
    ("hasSwimmingZone", "Biota_Akuarium", "string", True),
    ("hasOsmoticSensitivity", "Biota_Akuarium", "string", True),
    ("hasMaxSizeCm", "Biota_Akuarium", "float", True),
    ("hasMinTankSizeL", "Biota_Akuarium", "float", True),
    ("hasSizeBabyCm", "Biota_Akuarium", "float", True),
    ("hasSizeJuvenileCm", "Biota_Akuarium", "float", True),
    ("hasMinTankBabyL", "Biota_Akuarium", "float", True),
    ("hasMinTankJuvenileL", "Biota_Akuarium", "float", True),
    ("hasMinLengthBabyCm", "Biota_Akuarium", "float", True),
    ("hasMinWidthBabyCm", "Biota_Akuarium", "float", True),
    ("hasMinLengthJuvenileCm", "Biota_Akuarium", "float", True),
    ("hasMinWidthJuvenileCm", "Biota_Akuarium", "float", True),
    ("hasMinLengthAdultCm", "Biota_Akuarium", "float", True),
    ("hasMinWidthAdultCm", "Biota_Akuarium", "float", True),
    # Properti fase aktif per konsultasi (Dual-Horizon Growth Stage)
    ("hasActiveGrowthStage", "Biota_Akuarium", "string", True),
    ("hasActiveSizeCm", "Biota_Akuarium", "float", True),
    ("hasActiveMinTankL", "Biota_Akuarium", "float", True),
    ("hasActiveMinLengthCm", "Biota_Akuarium", "float", True),
    ("hasActiveMinWidthCm", "Biota_Akuarium", "float", True),
    # Properti Tangki & Infrastruktur
    ("hasTankLengthCm", "Tangki_Akuarium", "float", True),
    ("hasTankWidthCm", "Tangki_Akuarium", "float", True),
    ("hasMinPH", "Biota_Akuarium", "float", True),
    ("hasMaxPH", "Biota_Akuarium", "float", True),
    ("hasMinTempC", "Biota_Akuarium", "float", True),
    ("hasMaxTempC", "Biota_Akuarium", "float", True),
    ("hasCopperSensitivity", "Biota_Akuarium", "boolean", True),
    ("hasBioloadScore", "Biota_Akuarium", "integer", True),
    ("hasSchoolingMin", "Biota_Akuarium", "integer", True),
    ("hasTankVolumeL", "Tangki_Akuarium", "float", True),
    ("hasTotalBioload", "Tangki_Akuarium", "integer", True),
    ("hasLightHoursPerDay", "Tangki_Akuarium", "integer", True),
    ("hasManualInvertebrateFlag", "Tangki_Akuarium", "boolean", True),
    ("hasLongTravelTime", "Tangki_Akuarium", "boolean", True),
    ("hasFiltrationPower", "Sistem_Filtrasi", "integer", True),
    ("hasPHShiftDirection", "Hardscape_dan_Substrat", "string", True),
    ("hasDurationMinutes", "Protokol_Aklimatisasi", "integer", True),
    ("hasProcedureSteps", "Protokol_Aklimatisasi", "string", True),
    ("hasFeedingSchedule", "Jenis_Pakan", "string", True),
]
for dp, dom, xsd, is_func in data_properties:
    add_data_property(dp, dom, xsd, functional=is_func)


# ==============================================================================
# 4. LAPIS 1 & 2: FULL TAXONOMY & SROIQ(D) DEFINED CLASSES
# ==============================================================================
class_elements = {}
for o in sorted(df_master["Order_Class"].dropna().unique()):
    class_elements[o] = add_class(o, "Biota_Akuarium")

for _, r in df_master[["Order_Class", "Family_Class"]].drop_duplicates().iterrows():
    if r["Family_Class"] not in class_elements:
        class_elements[r["Family_Class"]] = add_class(r["Family_Class"], r["Order_Class"])

for _, r in df_master[["Family_Class", "Genus_Class"]].drop_duplicates().iterrows():
    if r["Genus_Class"] not in class_elements:
        class_elements[r["Genus_Class"]] = add_class(r["Genus_Class"], r["Family_Class"])

# Aksiom taksonomi: seluruh famili Atyidae (udang) & Neritidae (keong) sensitif tembaga
for taxon in ["Atyidae", "Neritidae"]:
    if taxon in class_elements:
        add_has_value_restriction(class_elements[taxon], "hasCopperSensitivity", "true", "boolean")

# [O] Defined Class berbasis owl:hasValue boolean
add_defined_has_value_class("CopperSensitiveBiota", "Biota_Akuarium", "hasCopperSensitivity", "true", "boolean")

# [(D)] Defined Classes berbasis Concrete Datatype Facets (xsd:minInclusive / maxInclusive / minExclusive / maxExclusive)
add_defined_datatype_facet_class(
    "TropicalWarmBiota", "Biota_Akuarium", "hasMinTempC", "float", [("minInclusive", "24.0")]
)
add_defined_datatype_facet_class(
    "CoolWaterBiota", "Biota_Akuarium", "hasMaxTempC", "float", [("maxInclusive", "25.0")]
)
add_defined_datatype_facet_class(
    "AcidophilicBiota", "Biota_Akuarium", "hasMaxPH", "float", [("maxExclusive", "7.0")]
)
add_defined_datatype_facet_class(
    "AlkaliphilicBiota", "Biota_Akuarium", "hasMinPH", "float", [("minExclusive", "7.2")]
)
add_defined_datatype_facet_class(
    "NanoBiota", "Biota_Akuarium", "hasMaxSizeCm", "float", [("maxInclusive", "5.0")]
)
add_defined_datatype_facet_class(
    "LargePredatorBiota", "Biota_Akuarium", "hasMaxSizeCm", "float", [("minInclusive", "20.0")]
)
add_defined_datatype_facet_class(
    "OverlitTank", "Tangki_Akuarium", "hasLightHoursPerDay", "integer", [("minExclusive", "10")]
)
add_defined_datatype_facet_class(
    "OptimalLightCycleTank",
    "Tangki_Akuarium",
    "hasLightHoursPerDay",
    "integer",
    [("minInclusive", "6"), ("maxInclusive", "8")],
)

# [U & C] Konstruktor Boolean Union & Complement pada Infrastruktur & Obat
add_defined_union_class("ActiveCO2System", "Sistem_CO2", ["CO2_DIY", "CO2_Tabung_Pressurized"])
add_defined_complement_class("CopperFreeMedication", "Obat_Akuarium", "Obat_Berbahan_Tembaga")

# Subkelas kategoris Biota_Akuarium (diklasifikasikan oleh SWRL tanpa xsd:string owl:hasValue)
for sub_cls in [
    "HighOsmoticSensitivityBiota",
    "TopDwellerBiota",
    "MiddleDwellerBiota",
    "BottomDwellerBiota",
    "CarnivorousBiota",
    "HerbivorousBiota",
    "OmnivorousBiota",
    "PeacefulBiota",
    "SemiAggressiveBiota",
    "AggressiveBiota",
]:
    add_class(sub_cls, "Biota_Akuarium")

# [Q] Defined Classes berbasis Qualified Cardinality Restrictions pada Tangki_Akuarium
add_defined_qualified_cardinality_class(
    "InvertebrateProtectedTank",
    "Tangki_Akuarium",
    "hasInhabitant",
    "CopperSensitiveBiota",
    "minQualifiedCardinality",
    1,
)
add_defined_qualified_cardinality_class(
    "MultiSpeciesCommunityTank",
    "Tangki_Akuarium",
    "hasInhabitant",
    "PeacefulBiota",
    "minQualifiedCardinality",
    2,
)
add_defined_qualified_cardinality_class(
    "SolitaryAggressiveTank",
    "Tangki_Akuarium",
    "hasInhabitant",
    "AggressiveBiota",
    "qualifiedCardinality",
    1,
)


# ==============================================================================
# 5. POPULATE ABOX: 180 CURATED SPECIES
# ==============================================================================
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


# ==============================================================================
# 6. POPULATE ABOX: INFRASTRUCTURE, PROXIES, FEED, ACCLIMATION, PATHOLOGY, ALERTS
# ==============================================================================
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

for ws in ext["water_sources"]:
    add_individual(ws["id"], ["Sumber_Air"], label=ws["label"])

for rc in ext["room_conditions"]:
    add_individual(rc["id"], ["Kondisi_Ruangan"], label=rc["label"])

for wo in ext["water_observations"]:
    add_individual(wo["id"], ["Observasi_Kondisi_Air"], label=wo["label"])

for eq in ext["supporting_equipment"]:
    add_individual(eq["id"], [eq["class"]], label=eq["label"])

for acc in ext["acclimation_protocols"]:
    add_individual(
        acc["id"],
        ["Protokol_Aklimatisasi"],
        data_props=[
            ("hasDurationMinutes", int(acc["duration_minutes"]), "integer"),
            ("hasProcedureSteps", " | ".join(acc["steps"]), "string"),
        ],
        label=acc["label"],
    )

for fd in ext["feed_types"]:
    add_individual(
        fd["id"],
        ["Jenis_Pakan"],
        data_props=[("hasFeedingSchedule", fd["feeding_schedule"], "string")],
        label=fd["label"],
    )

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

# Aserpsi Rantai Kausal Transitive (S): memicuDampakBerantai
causal_links = {
    "Sisa_Pakan_Menumpuk": "Stres_Amonia_New_Tank",
    "Tangki_Baru_Kurang_14_Hari": "Stres_Amonia_New_Tank",
    "Air_Berkabut_Putih": "Stres_Amonia_New_Tank",
    "Air_Bau_Amis_Busuk": "Stres_Amonia_New_Tank",
    "Stres_Amonia_New_Tank": "Alert_Nitrogen_Cycle_Toxicity",
}
for el in rdf_root.findall(f"{{{OWL_NS}}}NamedIndividual"):
    about_uri = el.attrib.get(f"{{{RDF_NS}}}about", "")
    ind_name = about_uri.split("#")[-1] if "#" in about_uri else ""
    if ind_name in causal_links:
        ET.SubElement(
            el,
            f"{{{NS}}}memicuDampakBerantai",
            {f"{{{RDF_NS}}}resource": f"{NS}{causal_links[ind_name]}"},
        )

# [O] Nominal Class Enumeration untuk Alert Kritis Tingkat Tinggi
add_nominal_enumeration_class(
    "CriticalTankHazardAlert",
    "Anomali_Ekosistem",
    [
        "Alert_Predation_Risk",
        "Alert_Aggression_Incompatibility",
        "Alert_Undersized_Tank",
        "Alert_Footprint_Too_Narrow",
        "Alert_Copper_Toxicity_Contraindication",
        "Alert_Risiko_Klorin_Kaporit",
    ],
)


# ==============================================================================
# 7. POPULATE BEGINNER DEMO SCENARIOS
# ==============================================================================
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
    label="Demo Awam Task 1: Setup Discus + Neon Tetra di 60L (Air PDAM Langsung, Karang Jahe, Ruang AC)",
)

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
    label="Demo Awam Task 4: Guppy Mogok Makan di Tangki Baru Berkabut & Ruang AC",
)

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
    label="Demo Awam Task 5: Pengobatan White Spot Guppy dengan Udang Hias (Blokir Tembaga)",
)


# ==============================================================================
# 8. SWRL RULES BUILDER (31 RULES: TBOX-SWRL SYNERGY + DUAL-HORIZON)
# ==============================================================================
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


# === TASK 1 RULES: ECOSYSTEM SETUP, DUAL-HORIZON, FOOTPRINT & SROIQ(D) PROXIES ===
add_swrl_rule(
    "Rule_01_Predation_Risk",
    "[Task 1] Karnivora berukuran dewasa >= 2x biota lain dalam tangki sama memicu Alert_Predation_Risk.",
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
    ],
)

add_swrl_rule(
    "Rule_01B_ActiveStage_Immediate_Predation",
    "[Task 1 Dual-Horizon] Karnivora dengan ukuran fase aktif saat ini >= 2x ukuran aktif biota lain memicu Alert_Predation_Risk.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_obj_prop_atom("hasInhabitant", "t", "b1"),
        create_obj_prop_atom("hasInhabitant", "t", "b2"),
        create_diff_ind_atom("b1", "b2"),
        create_data_prop_atom("hasDietType", "b1", "carnivore", is_var2=False, xsd_type="string"),
        create_data_prop_atom("hasActiveSizeCm", "b1", "as1"),
        create_data_prop_atom("hasActiveSizeCm", "b2", "as2"),
        create_builtin_atom_safe("multiply", [("var", "minActivePred", None), ("var", "as2", None), ("lit", "2.0", "float")]),
        create_builtin_atom_safe("greaterThanOrEqual", [("var", "as1", None), ("var", "minActivePred", None)]),
    ],
    [
        create_obj_prop_atom("preysOn", "b1", "b2"),
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Predation_Risk", is_var2=False),
    ],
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
    ],
)

add_swrl_rule(
    "Rule_03_Undersized_Tank",
    "[Task 1] Volume tangki lebih kecil dari kebutuhan minimal spesies dewasa memicu Alert_Undersized_Tank / Upgrade.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_data_prop_atom("hasTankVolumeL", "t", "vol"),
        create_obj_prop_atom("hasInhabitant", "t", "b"),
        create_data_prop_atom("hasMinTankSizeL", "b", "minVol"),
        create_builtin_atom_safe("lessThan", [("var", "vol", None), ("var", "minVol", None)]),
    ],
    [
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Future_Tank_Upgrade", is_var2=False),
    ],
)

add_swrl_rule(
    "Rule_03A_ActiveStage_Undersized_Tank",
    "[Task 1 Dual-Horizon] Volume tangki lebih kecil dari kebutuhan minimal fase aktif saat ini memicu Alert_Undersized_Tank.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_data_prop_atom("hasTankVolumeL", "t", "vol"),
        create_obj_prop_atom("hasInhabitant", "t", "b"),
        create_data_prop_atom("hasActiveMinTankL", "b", "actMinVol"),
        create_builtin_atom_safe("lessThan", [("var", "vol", None), ("var", "actMinVol", None)]),
    ],
    [
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Undersized_Tank", is_var2=False),
    ],
)

add_swrl_rule(
    "Rule_03B_Footprint_Length_Check",
    "[Task 1 Footprint] Panjang dasar tangki lebih kecil dari panjang renang minimal fase aktif memicu Alert_Footprint_Too_Narrow.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_data_prop_atom("hasTankLengthCm", "t", "tLen"),
        create_obj_prop_atom("hasInhabitant", "t", "b"),
        create_data_prop_atom("hasActiveMinLengthCm", "b", "minLen"),
        create_builtin_atom_safe("lessThan", [("var", "tLen", None), ("var", "minLen", None)]),
    ],
    [
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Footprint_Too_Narrow", is_var2=False),
    ],
)

add_swrl_rule(
    "Rule_03D_Footprint_Width_Check",
    "[Task 1 Footprint] Lebar dasar tangki lebih kecil dari lebar berbalik minimal fase aktif memicu Alert_Footprint_Too_Narrow.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_data_prop_atom("hasTankWidthCm", "t", "tWid"),
        create_obj_prop_atom("hasInhabitant", "t", "b"),
        create_data_prop_atom("hasActiveMinWidthCm", "b", "minWid"),
        create_builtin_atom_safe("lessThan", [("var", "tWid", None), ("var", "minWid", None)]),
    ],
    [
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Footprint_Too_Narrow", is_var2=False),
    ],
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
    ],
)

# Sinergi TBox SROIQ(D) (AcidophilicBiota & AlkaliphilicBiota) + SWRL:
add_swrl_rule(
    "Rule_05_Alkaline_Hardscape_Conflict",
    "[Task 1 SROIQ(D)] Hardscape_Alkalin + AcidophilicBiota (hasMaxPH < 7.0) memicu Alert_PH_Hardscape_Conflict.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_obj_prop_atom("hasHardscape", "t", "h"),
        create_class_atom("Hardscape_Alkalin", "h"),
        create_obj_prop_atom("hasInhabitant", "t", "b"),
        create_class_atom("AcidophilicBiota", "b"),
    ],
    [
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_PH_Hardscape_Conflict", is_var2=False),
    ],
)

add_swrl_rule(
    "Rule_06_Acidic_Hardscape_Conflict",
    "[Task 1 SROIQ(D)] Hardscape_Asam + AlkaliphilicBiota (hasMinPH > 7.2) memicu Alert_PH_Hardscape_Conflict.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_obj_prop_atom("hasHardscape", "t", "h"),
        create_class_atom("Hardscape_Asam", "h"),
        create_obj_prop_atom("hasInhabitant", "t", "b"),
        create_class_atom("AlkaliphilicBiota", "b"),
    ],
    [
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_PH_Hardscape_Conflict", is_var2=False),
    ],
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
    ],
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
    ],
)

add_swrl_rule(
    "Rule_09_Proxy_AC_Room_Cold_Risk",
    "[Task 1 SROIQ(D)] Ruangan ber-AC dengan TropicalWarmBiota (minTemp >= 24.0) memicu Alert_Suhu_Dingin_AC & Heater_Akuarium.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_obj_prop_atom("hasRoomCondition", "t", "Ruang_Ber_AC", is_var2=False),
        create_obj_prop_atom("hasInhabitant", "t", "b"),
        create_class_atom("TropicalWarmBiota", "b"),
    ],
    [
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Suhu_Dingin_AC", is_var2=False),
        create_obj_prop_atom("recommendsEquipment", "t", "Heater_Akuarium", is_var2=False),
    ],
)

add_swrl_rule(
    "Rule_10_Proxy_Hot_Sunlight_Risk",
    "[Task 1 SROIQ(D)] Ruangan panas / kena matahari dengan CoolWaterBiota (maxTemp <= 25.0) memicu Alert_Suhu_Terlalu_Panas.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_obj_prop_atom("hasRoomCondition", "t", "Ruang_Panas_Matahari", is_var2=False),
        create_obj_prop_atom("hasInhabitant", "t", "b"),
        create_class_atom("CoolWaterBiota", "b"),
    ],
    [
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Suhu_Terlalu_Panas", is_var2=False),
    ],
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
    ],
)

add_swrl_rule(
    "Rule_12_Algae_Bloom_LongLightHours",
    "[Task 1 SROIQ(D)] OverlitTank (hasLightHoursPerDay > 10) memicu Alert_Algae_Bloom_HighLight_NoCO2.",
    [
        create_class_atom("OverlitTank", "t"),
    ],
    [
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Algae_Bloom_HighLight_NoCO2", is_var2=False),
    ],
)

# === TASK 2 RULES: ACCLIMATION PROTOCOL RECOMMENDATION ===
add_swrl_rule(
    "Rule_13A_Acclimation_Drip_HighSensitivity",
    "[Task 2] Biota dengan sensitivitas osmotik tinggi wajib Metode_Drip_Acclimation.",
    [
        create_class_atom("Biota_Akuarium", "b"),
        create_data_prop_atom("hasOsmoticSensitivity", "b", "high", is_var2=False, xsd_type="string"),
    ],
    [
        create_obj_prop_atom("recommendedAcclimation", "b", "Metode_Drip_Acclimation", is_var2=False),
    ],
)

add_swrl_rule(
    "Rule_13B_Acclimation_Floating_LowMedium",
    "[Task 2] Biota dengan sensitivitas osmotik rendah menggunakan Metode_Floating_Bag_Bertahap.",
    [
        create_class_atom("Biota_Akuarium", "b"),
        create_data_prop_atom("hasOsmoticSensitivity", "b", "low", is_var2=False, xsd_type="string"),
    ],
    [
        create_obj_prop_atom("recommendedAcclimation", "b", "Metode_Floating_Bag_Bertahap", is_var2=False),
    ],
)

add_swrl_rule(
    "Rule_13C_Acclimation_Floating_Medium",
    "[Task 2] Biota sensitivitas osmotik sedang menggunakan Metode_Floating_Bag_Bertahap.",
    [
        create_class_atom("Biota_Akuarium", "b"),
        create_data_prop_atom("hasOsmoticSensitivity", "b", "medium", is_var2=False, xsd_type="string"),
    ],
    [
        create_obj_prop_atom("recommendedAcclimation", "b", "Metode_Floating_Bag_Bertahap", is_var2=False),
    ],
)

# === TASK 3 RULES: FEED RECOMMENDATION ===
add_swrl_rule(
    "Rule_14A_Feed_Micro_Floating",
    "[Task 3] Ikan omnivora kecil (<= 6 cm) zona tengah direkomendasikan Pelet_Micro_Apung.",
    [
        create_class_atom("Biota_Akuarium", "b"),
        create_data_prop_atom("hasDietType", "b", "omnivore", is_var2=False, xsd_type="string"),
        create_data_prop_atom("hasSwimmingZone", "b", "middle", is_var2=False, xsd_type="string"),
        create_data_prop_atom("hasMaxSizeCm", "b", "sz"),
        create_builtin_atom_safe("lessThanOrEqual", [("var", "sz", None), ("lit", "6.0", "float")]),
    ],
    [
        create_obj_prop_atom("recommendedFeed", "b", "Pelet_Micro_Apung", is_var2=False),
    ],
)

add_swrl_rule(
    "Rule_14B_Feed_Medium_Floating",
    "[Task 3] Ikan omnivora zona tengah (> 6 cm) direkomendasikan Pelet_Sedang_Apung.",
    [
        create_class_atom("Biota_Akuarium", "b"),
        create_data_prop_atom("hasDietType", "b", "omnivore", is_var2=False, xsd_type="string"),
        create_data_prop_atom("hasSwimmingZone", "b", "middle", is_var2=False, xsd_type="string"),
        create_data_prop_atom("hasMaxSizeCm", "b", "sz"),
        create_builtin_atom_safe("greaterThan", [("var", "sz", None), ("lit", "6.0", "float")]),
    ],
    [
        create_obj_prop_atom("recommendedFeed", "b", "Pelet_Sedang_Apung", is_var2=False),
    ],
)

add_swrl_rule(
    "Rule_14C_Feed_Top_Omnivore",
    "[Task 3] Ikan omnivora zona atas direkomendasikan Pelet_Sedang_Apung.",
    [
        create_class_atom("Biota_Akuarium", "b"),
        create_data_prop_atom("hasDietType", "b", "omnivore", is_var2=False, xsd_type="string"),
        create_data_prop_atom("hasSwimmingZone", "b", "top", is_var2=False, xsd_type="string"),
    ],
    [
        create_obj_prop_atom("recommendedFeed", "b", "Pelet_Sedang_Apung", is_var2=False),
    ],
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
    ],
)

add_swrl_rule(
    "Rule_14E_Feed_Herbivore_Bottom_Wafer",
    "[Task 3] Biota herbivora dasar direkomendasikan Wafer_Tenggelam_Herbivora.",
    [
        create_class_atom("Biota_Akuarium", "b"),
        create_data_prop_atom("hasDietType", "b", "herbivore", is_var2=False, xsd_type="string"),
        create_data_prop_atom("hasSwimmingZone", "b", "bottom", is_var2=False, xsd_type="string"),
    ],
    [
        create_obj_prop_atom("recommendedFeed", "b", "Wafer_Tenggelam_Herbivora", is_var2=False),
    ],
)

add_swrl_rule(
    "Rule_14F_Feed_Omnivore_Bottom_Sinking",
    "[Task 3] Biota omnivora dasar direkomendasikan Pelet_Tenggelam_Omnivora.",
    [
        create_class_atom("Biota_Akuarium", "b"),
        create_data_prop_atom("hasDietType", "b", "omnivore", is_var2=False, xsd_type="string"),
        create_data_prop_atom("hasSwimmingZone", "b", "bottom", is_var2=False, xsd_type="string"),
    ],
    [
        create_obj_prop_atom("recommendedFeed", "b", "Pelet_Tenggelam_Omnivora", is_var2=False),
    ],
)

add_swrl_rule(
    "Rule_14G_Feed_Herbivore_Floating_Middle",
    "[Task 3] Biota herbivora zona tengah direkomendasikan Pelet_Herbivora_Apung.",
    [
        create_class_atom("Biota_Akuarium", "b"),
        create_data_prop_atom("hasDietType", "b", "herbivore", is_var2=False, xsd_type="string"),
        create_data_prop_atom("hasSwimmingZone", "b", "middle", is_var2=False, xsd_type="string"),
    ],
    [
        create_obj_prop_atom("recommendedFeed", "b", "Pelet_Herbivora_Apung", is_var2=False),
    ],
)

add_swrl_rule(
    "Rule_14G_Feed_Herbivore_Floating_Top",
    "[Task 3] Biota herbivora zona atas direkomendasikan Pelet_Herbivora_Apung.",
    [
        create_class_atom("Biota_Akuarium", "b"),
        create_data_prop_atom("hasDietType", "b", "herbivore", is_var2=False, xsd_type="string"),
        create_data_prop_atom("hasSwimmingZone", "b", "top", is_var2=False, xsd_type="string"),
    ],
    [
        create_obj_prop_atom("recommendedFeed", "b", "Pelet_Herbivora_Apung", is_var2=False),
    ],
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
    ],
)

add_swrl_rule(
    "Rule_15B_Task4_CloudyWater_LossOfAppetite",
    "[Task 4] Ikan mogok makan + air berkabut putih -> diagnosa Stres_Amonia_New_Tank.",
    [
        create_class_atom("Tangki_Akuarium", "t"),
        create_obj_prop_atom("hasWaterObservation", "t", "Air_Berkabut_Putih", is_var2=False),
        create_obj_prop_atom("hasInhabitant", "t", "b"),
        create_obj_prop_atom("hasSymptom", "b", "Gejala_Tidak_Nafsu_Makan", is_var2=False),
    ],
    [
        create_obj_prop_atom("causedBy", "b", "Stres_Amonia_New_Tank", is_var2=False),
        create_obj_prop_atom("mitigatedBy", "t", "Mitigasi_Water_Change_Bakteri_Starter", is_var2=False),
    ],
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
    ],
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
    ],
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
    ],
)

add_swrl_rule(
    "Rule_18A_Copper_Block_By_Invertebrate_Taxon",
    "[Task 5 SROIQ(D)] InvertebrateProtectedTank (>= 1 CopperSensitiveBiota) memblokir Obat_Berbahan_Tembaga.",
    [
        create_class_atom("InvertebrateProtectedTank", "t"),
        create_obj_prop_atom("hasInhabitant", "t", "b1"),
        create_obj_prop_atom("recommendedTreatment", "b1", "m"),
        create_class_atom("Obat_Berbahan_Tembaga", "m"),
        create_obj_prop_atom("hasInhabitant", "t", "b2"),
        create_class_atom("CopperSensitiveBiota", "b2"),
    ],
    [
        create_obj_prop_atom("contraindicatedWith", "m", "b2"),
        create_obj_prop_atom("blockedMedicationInTank", "t", "m"),
        create_obj_prop_atom("triggersAnomaly", "t", "Alert_Copper_Toxicity_Contraindication", is_var2=False),
        create_obj_prop_atom("hasTreatmentProtocol", "b1", "Protokol_Terapi_Aman_NonTembaga", is_var2=False),
    ],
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
    ],
)


# ==============================================================================
# 9. WRITE OUTPUT OWL FILE (AND SYNC TO backend/data IF PRESENT)
# ==============================================================================
raw_xml = ET.tostring(rdf_root, encoding="utf-8")
pretty_xml = minidom.parseString(raw_xml).toprettyxml(indent="  ", encoding="utf-8")

data_out_dir = SCRIPT_DIR.parent / "data"
if data_out_dir.exists() and data_out_dir.is_dir():
    output_targets = [(data_out_dir / "aquarium_kbr_v3.owl").resolve()]
else:
    output_targets = [Path("aquarium_kbr_v3.owl").resolve()]

for out_path in output_targets:
    out_path.write_bytes(pretty_xml)
    print(f"[SUKSES] File ontologi SROIQ(D) tersimpan ke: {out_path}")
