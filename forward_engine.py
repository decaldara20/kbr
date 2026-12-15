import json
import logging
import math
import tempfile
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import pandas as pd

from trace_formatter import RuleTraceItem, clean_steps_list, format_warning

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OWL_PATH = DATA_DIR / "aquarium_kbr_v3.owl"
ABOX_CSV_PATH = DATA_DIR / "abox_species_curated_v3.csv"
EXTENSIONS_JSON_PATH = DATA_DIR / "knowledge_extensions_v2.json"

try:
    from owlready2 import World, sync_reasoner_pellet, declare_datatype

    # Match Python float literals to the xsd:float ranges used by the ontology.
    declare_datatype(float, "http://www.w3.org/2001/XMLSchema#float", float, str)
    OWLREADY2_AVAILABLE = True
except ImportError:
    OWLREADY2_AVAILABLE = False


class AquariumForwardEngine:
    """
    Mesin Penalaran Forward Chaining v3.1 (SROIQ(D) + Pellet SWRL Direct Inference Consumer)
    - Tahap 2 & 3 Refactoring (Zero-Hardcode Ontology-Driven):
      1. Metadata infrastruktur (daya filtrasi, hardscape pH shift, lampu, CO2, label alert, & profil
         spesies) diekstrak langsung dari graf OWL `aquarium_kbr_v3.owl` (Single Source of Truth),
         sehingga perubahan melalui Protege otomatis terbaca tanpa mengubah kode Python.
      2. Hasil inferensi Pellet (triggersAnomaly, recommendsEquipment, mitigatedBy, blockedMedicationInTank,
         preysOn, incompatibleWith, recommendedAcclimation, recommendedFeed, serta kelas terdefinisi
         SROIQ(D) seperti InvertebrateProtectedTank, OverlitTank, TropicalWarmBiota, AcidophilicBiota,
         AlkaliphilicBiota) dikonsumsi langsung untuk membangun peringatan & Reasoning Trace.
      3. Blok fallback deterministik hanya aktif jika JVM / Owlready2 tidak tersedia di server.
    """

    STAGE_LABELS = {
        "baby": "Baby / Anakan",
        "remaja": "Remaja / Sub-Adult",
        "dewasa": "Dewasa",
    }

    STAGE_BIOLOAD_MULTIPLIER = {
        "baby": 0.4,
        "remaja": 0.7,
        "dewasa": 1.0,
    }

    DEMO_TANK_IDS = {
        "Demo_Awam_Task1_Ekosistem_Ideal",
        "Demo_Awam_Task4_Kendala_Mogok_Makan",
        "Demo_Awam_Task5_Pengobatan_Aman_Udang",
    }

    def __init__(
        self,
        owl_path: Path = OWL_PATH,
        abox_csv_path: Path = ABOX_CSV_PATH,
        extensions_path: Path = EXTENSIONS_JSON_PATH,
    ):
        self.owl_path = Path(owl_path)
        self.df_species = pd.read_csv(abox_csv_path)
        self.species_map: Dict[str, Dict[str, Any]] = {}
        for _, row in self.df_species.iterrows():
            rec = row.to_dict()
            self.species_map[rec["Species_Individual"]] = rec

        self.all_species_ids = set(self.species_map.keys())

        with open(extensions_path, "r", encoding="utf-8") as f:
            self.ext = json.load(f)

        self.water_sources = {x["id"]: x for x in self.ext["water_sources"]}
        self.room_conditions = {x["id"]: x for x in self.ext["room_conditions"]}
        self.water_observations = {x["id"]: x for x in self.ext["water_observations"]}
        self.supporting_equipment = {x["id"]: x for x in self.ext["supporting_equipment"]}
        self.acclimation_protocols = {x["id"]: x for x in self.ext["acclimation_protocols"]}
        self.feed_types = {x["id"]: x for x in self.ext["feed_types"]}

        # Kamus dinamis yang dimuat langsung dari graf OWL (bukan hardcode di Python)
        self.filter_power_map: Dict[str, Tuple[int, str]] = {}
        self.hardscape_shift_map: Dict[str, Tuple[str, str]] = {}
        self.light_class_map: Dict[str, Tuple[str, str]] = {}
        self.co2_class_map: Dict[str, Tuple[str, str]] = {}
        self.alert_labels: Dict[str, str] = {}

        self._master_owl_bytes: Optional[bytes] = None
        self._pellet_cache: Dict[Tuple[Any, ...], Dict[str, Any]] = {}
        self.pellet_ready = False
        self.pellet_last_error: Optional[str] = None

        if not self.owl_path.exists():
            self.pellet_last_error = f"File ontologi tidak ditemukan: {self.owl_path}"
            logger.warning("[KBR-Pellet] %s", self.pellet_last_error)
        else:
            try:
                raw_text = self.owl_path.read_text(encoding="utf-8")
                if "rdfs:resource=" in raw_text:
                    raw_text = raw_text.replace("rdfs:resource=", "rdf:resource=")
                self._master_owl_bytes = raw_text.encode("utf-8")
                root = ET.fromstring(self._master_owl_bytes)
                self._extract_abox_metadata_from_owl(root)
                if OWLREADY2_AVAILABLE:
                    self.pellet_ready = True
                else:
                    self.pellet_last_error = "Package owlready2 belum terinstal di environment Python aktif."
                    logger.warning("[KBR-Pellet] %s", self.pellet_last_error)
            except Exception as exc:
                self._master_owl_bytes = None
                self.pellet_ready = False
                self.pellet_last_error = f"Gagal memuat ontologi OWL: {type(exc).__name__}: {exc}"
                logger.warning("[KBR-Pellet] %s", self.pellet_last_error)

    @property
    def FILTER_POWER_MAP(self) -> Dict[str, Tuple[int, str]]:
        """Alias kompatibilitas untuk main.py/backward_engine.py (nilai dimuat dinamis dari OWL)."""
        return self.filter_power_map

    @property
    def HARDSCAPE_SHIFT_MAP(self) -> Dict[str, Tuple[str, str]]:
        """Alias kompatibilitas untuk main.py/backward_engine.py (nilai dimuat dinamis dari OWL)."""
        return self.hardscape_shift_map

    @property
    def LIGHT_CLASS_MAP(self) -> Dict[str, Tuple[str, str]]:
        """Alias kompatibilitas untuk main.py/backward_engine.py (nilai dimuat dinamis dari OWL)."""
        return self.light_class_map

    @property
    def CO2_CLASS_MAP(self) -> Dict[str, Tuple[str, str]]:
        """Alias kompatibilitas untuk main.py/backward_engine.py (nilai dimuat dinamis dari OWL)."""
        return self.co2_class_map

    def _extract_abox_metadata_from_owl(self, root: ET.Element) -> None:
        """
        Membaca individu infrastruktur, hardscape, filter, alert, & override spesies langsung dari
        file aquarium_kbr_v3.owl agar perubahan di Protege langsung tercermin saat runtime.
        """
        RDF_NS = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
        RDFS_NS = "http://www.w3.org/2000/01/rdf-schema#"
        OWL_NS = "http://www.w3.org/2002/07/owl#"
        NS = "http://www.semanticweb.org/team7/ontologies/2026/aquarium-expert-system#"

        filter_classes = {"Tanpa_Filter", "Filter_Biologis", "Filter_Mekanis", "Filter_Kimiawi"}
        hardscape_class_to_shift = {
            "Hardscape_Alkalin": "alkaline",
            "Hardscape_Asam": "acidic",
            "Hardscape_Netral": "neutral",
        }
        light_classes = {"Lampu_Low_Light", "Lampu_Medium_Light", "Lampu_High_Light"}
        co2_classes = {"Tanpa_CO2", "CO2_DIY", "CO2_Tabung_Pressurized"}
        alert_classes = {
            "Anomali_Ekosistem", "Algae_Bloom", "Ammonia_Spike", "PH_Conflict_Alert",
            "Overstocking_Warning", "Predation_Risk", "Copper_Toxicity_Alert",
            "Chlorine_Toxicity_Alert", "Temperature_Alert",
        }

        owl_prop_to_csv_col = {
            "hasCommonNameID": ("Common_Name_ID", str),
            "hasDietType": ("dietType", str),
            "hasTemperament": ("temperament", str),
            "hasSwimmingZone": ("swimmingZone", str),
            "hasOsmoticSensitivity": ("osmoticSensitivity", str),
            "hasMaxSizeCm": ("maxSize_cm", float),
            "hasMinTankSizeL": ("minTankSize_L", float),
            "hasSizeBabyCm": ("size_baby_cm", float),
            "hasSizeJuvenileCm": ("size_juvenile_cm", float),
            "hasMinTankBabyL": ("minTank_baby_L", float),
            "hasMinTankJuvenileL": ("minTank_juvenile_L", float),
            "hasMinLengthBabyCm": ("minLength_baby_cm", float),
            "hasMinWidthBabyCm": ("minWidth_baby_cm", float),
            "hasMinLengthJuvenileCm": ("minLength_juvenile_cm", float),
            "hasMinWidthJuvenileCm": ("minWidth_juvenile_cm", float),
            "hasMinLengthAdultCm": ("minLength_adult_cm", float),
            "hasMinWidthAdultCm": ("minWidth_adult_cm", float),
            "hasMinPH": ("min_pH", float),
            "hasMaxPH": ("max_pH", float),
            "hasMinTempC": ("min_temp_C", float),
            "hasMaxTempC": ("max_temp_C", float),
            "hasCopperSensitivity": ("copperSensitivity", lambda v: str(v).lower() == "true"),
            "hasBioloadScore": ("bioloadScore", int),
            "hasSchoolingMin": ("schoolingMin", int),
        }

        for ind in root.findall(f"{{{OWL_NS}}}NamedIndividual"):
            about = ind.attrib.get(f"{{{RDF_NS}}}about", "")
            ind_id = about.split("#")[-1] if "#" in about else about
            if not ind_id:
                continue

            types = set()
            for t_el in ind.findall(f"{{{RDF_NS}}}type"):
                res = t_el.attrib.get(f"{{{RDF_NS}}}resource", "")
                if "#" in res:
                    types.add(res.split("#")[-1])

            lbl_el = ind.find(f"{{{RDFS_NS}}}label")
            label = lbl_el.text.strip() if (lbl_el is not None and lbl_el.text) else ind_id

            if types & filter_classes:
                pwr_el = ind.find(f"{{{NS}}}hasFiltrationPower")
                pwr = int(pwr_el.text) if (pwr_el is not None and pwr_el.text) else 6
                self.filter_power_map[ind_id] = (pwr, label)

            for h_cls, default_shift in hardscape_class_to_shift.items():
                if h_cls in types:
                    shift_el = ind.find(f"{{{NS}}}hasPHShiftDirection")
                    shift_val = shift_el.text.strip() if (shift_el is not None and shift_el.text) else default_shift
                    self.hardscape_shift_map[ind_id] = (shift_val, label)

            for l_cls in light_classes:
                if l_cls in types:
                    self.light_class_map[ind_id] = (l_cls, label)

            for c_cls in co2_classes:
                if c_cls in types:
                    self.co2_class_map[ind_id] = (c_cls, label)

            if types & alert_classes:
                self.alert_labels[ind_id] = label

            # Sinkronkan nilai atribut spesies dari OWL jika diubah via Protege
            if ind_id in self.species_map:
                sp_rec = self.species_map[ind_id]
                for owl_p, (csv_col, caster) in owl_prop_to_csv_col.items():
                    p_el = ind.find(f"{{{NS}}}{owl_p}")
                    if p_el is not None and p_el.text is not None:
                        try:
                            sp_rec[csv_col] = caster(p_el.text.strip())
                        except Exception:
                            pass

    @staticmethod
    def _extract_named_classes(entity: Any) -> List[str]:
        """Mengambil nama kelas OWL (ThingClass) secara aman tanpa memicu hash/getattr pada ClassConstruct (OneOf/Restriction)."""
        names: List[str] = []
        try:
            for c in getattr(entity, "is_a", []):
                if isinstance(c, type):
                    cname = getattr(c, "name", None)
                    if isinstance(cname, str):
                        names.append(cname)
        except Exception:
            pass
        return names

    @staticmethod
    def _set_data_prop(onto: Any, entity: Any, prop_name: str, value: Any) -> None:
        """Menetapkan nilai DatatypeProperty secara aman baik FunctionalProperty (skalar) maupun non-fungsional (list)."""
        prop_cls = getattr(onto, prop_name, None)
        if prop_cls is None or not hasattr(entity, prop_name):
            return
        is_functional = any(
            getattr(base, "name", "") == "FunctionalProperty"
            for base in getattr(prop_cls, "is_a", [])
        )
        setattr(entity, prop_name, value if is_functional else [value])

    @staticmethod
    def _format_number(val: float) -> str:
        rounded = round(float(val), 1)
        return str(int(rounded)) if rounded.is_integer() else f"{rounded:.1f}"

    def resolve_species(self, query_or_id: str) -> Optional[Dict[str, Any]]:
        if query_or_id in self.species_map:
            return self.species_map[query_or_id]
        q_lower = query_or_id.strip().lower()
        for sp_id, rec in self.species_map.items():
            if sp_id.lower() == q_lower or q_lower in str(rec["Common_Name_ID"]).lower():
                return rec
        return None

    def get_stage_profile(self, sp: Dict[str, Any], growth_stage: str) -> Dict[str, Any]:
        """Mengembalikan parameter ukuran, kebutuhan tangki, footprint, & faktor bioload sesuai fase."""
        stage = growth_stage.lower().strip() if growth_stage else "dewasa"
        if stage not in ("baby", "remaja", "dewasa"):
            stage = "dewasa"

        if stage == "baby":
            curr_cm = float(sp.get("size_baby_cm", sp["maxSize_cm"]))
            curr_tank_l = float(sp.get("minTank_baby_L", sp["minTankSize_L"]))
            curr_len_cm = float(sp.get("minLength_baby_cm", 30.0))
            curr_wid_cm = float(sp.get("minWidth_baby_cm", 20.0))
        elif stage == "remaja":
            curr_cm = float(sp.get("size_juvenile_cm", sp["maxSize_cm"]))
            curr_tank_l = float(sp.get("minTank_juvenile_L", sp["minTankSize_L"]))
            curr_len_cm = float(sp.get("minLength_juvenile_cm", 45.0))
            curr_wid_cm = float(sp.get("minWidth_juvenile_cm", 25.0))
        else:
            curr_cm = float(sp["maxSize_cm"])
            curr_tank_l = float(sp["minTankSize_L"])
            curr_len_cm = float(sp.get("minLength_adult_cm", 60.0))
            curr_wid_cm = float(sp.get("minWidth_adult_cm", 30.0))

        mult = self.STAGE_BIOLOAD_MULTIPLIER[stage]
        eff_bioload_per_fish = max(1, int(math.ceil(int(sp["bioloadScore"]) * mult)))

        return {
            "stage": stage,
            "stage_label": self.STAGE_LABELS[stage],
            "current_size_cm": curr_cm,
            "adult_size_cm": float(sp["maxSize_cm"]),
            "current_min_tank_l": curr_tank_l,
            "adult_min_tank_l": float(sp["minTankSize_L"]),
            "current_min_length_cm": curr_len_cm,
            "current_min_width_cm": curr_wid_cm,
            "adult_min_length_cm": float(sp.get("minLength_adult_cm", curr_len_cm)),
            "adult_min_width_cm": float(sp.get("minWidth_adult_cm", curr_wid_cm)),
            "effective_bioload_per_fish": eff_bioload_per_fish,
        }

    def _build_scoped_owl_bytes(self, active_species_ids: List[str]) -> bytes:
        """
        Query-Scoped Ephemeral Ontology Pruning:
        Memangkas individu spesies yang tidak terlibat dalam query saat ini serta
        membatasi aksiom owl:AllDifferent hanya antar-penghuni tangki aktif sehingga
        eksekusi Pellet SROIQ(D) + SWRL tetap < 10 detik.
        """
        assert self._master_owl_bytes is not None
        RDF_NS = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
        RDFS_NS = "http://www.w3.org/2000/01/rdf-schema#"
        OWL_NS = "http://www.w3.org/2002/07/owl#"
        XSD_NS = "http://www.w3.org/2001/XMLSchema#"
        SWRL_NS = "http://www.w3.org/2003/11/swrl#"
        SWRLB_NS = "http://www.w3.org/2003/11/swrlb#"
        NS = "http://www.semanticweb.org/team7/ontologies/2026/aquarium-expert-system#"

        ET.register_namespace("", NS)
        ET.register_namespace("rdf", RDF_NS)
        ET.register_namespace("rdfs", RDFS_NS)
        ET.register_namespace("owl", OWL_NS)
        ET.register_namespace("xsd", XSD_NS)
        ET.register_namespace("swrl", SWRL_NS)
        ET.register_namespace("swrlb", SWRLB_NS)

        root = ET.fromstring(self._master_owl_bytes)
        active_set = set(active_species_ids)
        to_remove = []

        for child in list(root):
            if child.tag == f"{{{OWL_NS}}}NamedIndividual":
                about = child.attrib.get(f"{{{RDF_NS}}}about", "")
                local_name = about.split("#")[-1] if "#" in about else about
                if local_name in self.DEMO_TANK_IDS or (
                    local_name in self.all_species_ids and local_name not in active_set
                ):
                    to_remove.append(child)
            elif child.tag == f"{{{OWL_NS}}}AllDifferent":
                if len(active_set) < 2:
                    to_remove.append(child)
                else:
                    members = child.find(f"{{{OWL_NS}}}distinctMembers")
                    if members is not None:
                        for desc in list(members):
                            members.remove(desc)
                        for sp_id in sorted(active_set):
                            ET.SubElement(
                                members,
                                f"{{{RDF_NS}}}Description",
                                {f"{{{RDF_NS}}}about": f"{NS}{sp_id}"},
                            )

        for el in to_remove:
            root.remove(el)

        return ET.tostring(root, encoding="utf-8", xml_declaration=True)

    def _run_pellet_on_ephemeral_tank(
        self,
        species_ids: List[str],
        volume_l: float,
        total_bioload: int,
        panjang_cm: Optional[float] = None,
        lebar_cm: Optional[float] = None,
        filter_id: Optional[str] = None,
        hardscape_ids: Optional[List[str]] = None,
        water_source_id: Optional[str] = None,
        room_condition_id: Optional[str] = None,
        lighting_id: Optional[str] = None,
        co2_id: Optional[str] = None,
        light_hours: Optional[int] = None,
        water_obs_ids: Optional[List[str]] = None,
        manual_invertebrate_flag: bool = False,
        long_travel_time: bool = False,
        symptom_assertions: Optional[List[Tuple[str, str]]] = None,
        inhabitant_profiles: Optional[List[Tuple[str, Dict[str, Any]]]] = None,
    ) -> Tuple[str, Dict[str, Any]]:
        if not (self.pellet_ready and self._master_owl_bytes is not None):
            return "PYTHON_DETERMINISTIC_SWRL_MIRROR", {}

        stage_sig = tuple(
            sorted(
                (sp_id, prof["stage"], round(float(prof["current_size_cm"]), 2))
                for sp_id, prof in (inhabitant_profiles or [])
            )
        )
        cache_key = (
            tuple(sorted(set(species_ids))),
            round(float(volume_l), 2),
            int(total_bioload),
            round(float(panjang_cm), 2) if panjang_cm is not None else None,
            round(float(lebar_cm), 2) if lebar_cm is not None else None,
            filter_id,
            tuple(sorted(set(hardscape_ids or []))),
            water_source_id,
            room_condition_id,
            lighting_id,
            co2_id,
            int(light_hours) if light_hours is not None else None,
            tuple(sorted(set(water_obs_ids or []))),
            bool(manual_invertebrate_flag),
            bool(long_travel_time),
            tuple(sorted({(s[0], s[1]) for s in (symptom_assertions or [])})),
            stage_sig,
        )
        if cache_key in self._pellet_cache:
            return "OWLREADY2_PELLET_REASONER", dict(self._pellet_cache[cache_key])

        temp_world = None
        temp_owl_path = DATA_DIR / f"_tmp_scoped_{uuid.uuid4().hex[:8]}.owl"

        try:
            scoped_bytes = self._build_scoped_owl_bytes(species_ids)
            try:
                temp_owl_path.write_bytes(scoped_bytes)
            except OSError:
                temp_owl_path = Path(tempfile.gettempdir()) / f"_tmp_scoped_{uuid.uuid4().hex[:8]}.owl"
                temp_owl_path.write_bytes(scoped_bytes)

            temp_world = World()
            onto = temp_world.get_ontology(str(temp_owl_path.resolve())).load()

            with onto:
                TangkiCls = getattr(onto, "Tangki_Akuarium")
                temp_tank = TangkiCls(f"Temp_Tank_{uuid.uuid4().hex[:8]}")
                self._set_data_prop(onto, temp_tank, "hasTankVolumeL", float(volume_l))
                self._set_data_prop(onto, temp_tank, "hasTotalBioload", int(total_bioload))

                if panjang_cm is not None:
                    self._set_data_prop(onto, temp_tank, "hasTankLengthCm", float(panjang_cm))
                if lebar_cm is not None:
                    self._set_data_prop(onto, temp_tank, "hasTankWidthCm", float(lebar_cm))
                if light_hours is not None:
                    self._set_data_prop(onto, temp_tank, "hasLightHoursPerDay", int(light_hours))
                if manual_invertebrate_flag:
                    self._set_data_prop(onto, temp_tank, "hasManualInvertebrateFlag", True)
                if long_travel_time:
                    self._set_data_prop(onto, temp_tank, "hasLongTravelTime", True)

                profile_lookup = {sp_id: prof for sp_id, prof in (inhabitant_profiles or [])}

                for sp_id in species_ids:
                    sp_ind = getattr(onto, sp_id, None)
                    if sp_ind is not None:
                        temp_tank.hasInhabitant.append(sp_ind)
                        prof = profile_lookup.get(sp_id)
                        if prof is not None:
                            self._set_data_prop(onto, sp_ind, "hasActiveGrowthStage", str(prof["stage"]))
                            self._set_data_prop(onto, sp_ind, "hasActiveSizeCm", float(prof["current_size_cm"]))
                            self._set_data_prop(onto, sp_ind, "hasActiveMinTankL", float(prof["current_min_tank_l"]))
                            self._set_data_prop(onto, sp_ind, "hasActiveMinLengthCm", float(prof["current_min_length_cm"]))
                            self._set_data_prop(onto, sp_ind, "hasActiveMinWidthCm", float(prof["current_min_width_cm"]))

                if filter_id and getattr(onto, filter_id, None):
                    temp_tank.hasFilter.append(getattr(onto, filter_id))

                for h_id in (hardscape_ids or []):
                    if getattr(onto, h_id, None):
                        temp_tank.hasHardscape.append(getattr(onto, h_id))

                if water_source_id and getattr(onto, water_source_id, None):
                    temp_tank.hasWaterSource.append(getattr(onto, water_source_id))

                if room_condition_id and getattr(onto, room_condition_id, None):
                    temp_tank.hasRoomCondition.append(getattr(onto, room_condition_id))

                if lighting_id and getattr(onto, lighting_id, None):
                    temp_tank.hasLighting.append(getattr(onto, lighting_id))

                if co2_id and getattr(onto, co2_id, None):
                    temp_tank.hasCO2System.append(getattr(onto, co2_id))

                for obs_id in (water_obs_ids or []):
                    if getattr(onto, obs_id, None):
                        temp_tank.hasWaterObservation.append(getattr(onto, obs_id))

                for sp_id, sym_id in (symptom_assertions or []):
                    sp_ind = getattr(onto, sp_id, None)
                    sym_ind = getattr(onto, sym_id, None)
                    if sp_ind is not None and sym_ind is not None:
                        if sym_ind not in sp_ind.hasSymptom:
                            sp_ind.hasSymptom.append(sym_ind)

                sync_reasoner_pellet(
                    onto,
                    infer_property_values=True,
                    infer_data_property_values=False,
                    debug=0,
                )

            predation_pairs: List[Tuple[str, str]] = []
            incompatible_pairs: List[Tuple[str, str]] = []
            inferred_species_classes: Dict[str, List[str]] = {}
            recommended_acclimation: Dict[str, List[str]] = {}
            recommended_feed: Dict[str, List[str]] = {}
            diagnosed_with: Dict[str, List[str]] = {}
            caused_by: Dict[str, List[str]] = {}
            recommended_treatment: Dict[str, List[str]] = {}
            treatment_protocols: Dict[str, List[str]] = {}

            for sp_id in set(species_ids):
                sp_ind = getattr(onto, sp_id, None)
                if sp_ind is None:
                    continue
                inferred_species_classes[sp_id] = self._extract_named_classes(sp_ind)
                for prey in getattr(sp_ind, "preysOn", []):
                    predation_pairs.append((sp_id, prey.name))
                for inc in getattr(sp_ind, "incompatibleWith", []):
                    incompatible_pairs.append((sp_id, inc.name))
                recommended_acclimation[sp_id] = [
                    x.name for x in getattr(sp_ind, "recommendedAcclimation", [])
                ]
                recommended_feed[sp_id] = [
                    x.name for x in getattr(sp_ind, "recommendedFeed", [])
                ]
                diagnosed_with[sp_id] = [
                    x.name for x in getattr(sp_ind, "diagnosedWith", [])
                ]
                caused_by[sp_id] = [
                    x.name for x in getattr(sp_ind, "causedBy", [])
                ]
                recommended_treatment[sp_id] = [
                    x.name for x in getattr(sp_ind, "recommendedTreatment", [])
                ]
                treatment_protocols[sp_id] = [
                    x.name for x in getattr(sp_ind, "hasTreatmentProtocol", [])
                ]

            inferred = {
                "anomalies": [x.name for x in getattr(temp_tank, "triggersAnomaly", [])],
                "recommended_equipment": [x.name for x in getattr(temp_tank, "recommendsEquipment", [])],
                "mitigations": [x.name for x in getattr(temp_tank, "mitigatedBy", [])],
                "blocked_medications": [x.name for x in getattr(temp_tank, "blockedMedicationInTank", [])],
                "predation_victims_in_tank": [x.name for x in getattr(temp_tank, "hasPredationVictimInTank", [])],
                "inferred_tank_classes": self._extract_named_classes(temp_tank),
                "predation_pairs": predation_pairs,
                "incompatible_pairs": incompatible_pairs,
                "inferred_species_classes": inferred_species_classes,
                "recommended_acclimation": recommended_acclimation,
                "recommended_feed": recommended_feed,
                "diagnosed_with": diagnosed_with,
                "caused_by": caused_by,
                "recommended_treatment": recommended_treatment,
                "treatment_protocols": treatment_protocols,
            }
            self._pellet_cache[cache_key] = dict(inferred)
            return "OWLREADY2_PELLET_REASONER", inferred

        except Exception as exc:
            self.pellet_last_error = f"Pellet reasoner fallback: {type(exc).__name__}: {exc}"
            logger.warning("[KBR-Pellet] %s", self.pellet_last_error)
            return "PYTHON_DETERMINISTIC_SWRL_MIRROR", {}
        finally:
            if temp_world is not None:
                try:
                    temp_world.close()
                except Exception:
                    pass
            if temp_owl_path.exists():
                try:
                    temp_owl_path.unlink()
                except Exception:
                    pass

    def evaluate_task1_ecosystem(
        self,
        inhabitants: List[Dict[str, Any]],  # [{"species_id": "...", "count": 1, "growth_stage": "baby"}]
        panjang_cm: float,
        lebar_cm: float,
        tinggi_cm: float,
        filter_id: str,
        hardscape_ids: List[str],
        water_source_id: str,
        room_condition_id: str,
        lighting_id: str,
        co2_id: str,
        light_hours_per_day: int = 8,
        has_live_plants_or_shelter: bool = True,
    ) -> Dict[str, Any]:
        """
        Task 1 v3.1: Dual-Horizon Reasoning + Ecological Footprint berbasis inferensi langsung
        Pellet SROIQ(D) & SWRL (tanpa duplikasi aturan hardcode saat Pellet aktif).
        """
        volume_l = round((float(panjang_cm) * float(lebar_cm) * float(tinggi_cm)) / 1000.0, 1)
        vol_str = self._format_number(volume_l)
        tank_len = float(max(panjang_cm, lebar_cm))
        tank_wid = float(min(panjang_cm, lebar_cm))

        resolved_list: List[Tuple[Dict[str, Any], int, Dict[str, Any]]] = []
        total_bioload = 0
        total_fish_count = 0
        zone_counts = {"top": 0, "middle": 0, "bottom": 0}

        for item in inhabitants:
            sp = self.resolve_species(item["species_id"])
            if not sp:
                continue
            cnt = max(1, int(item.get("count", 1)))
            stage = str(item.get("growth_stage", "dewasa"))
            prof = self.get_stage_profile(sp, stage)
            resolved_list.append((sp, cnt, prof))
            total_bioload += prof["effective_bioload_per_fish"] * cnt
            total_fish_count += cnt
            zone_counts[sp["swimmingZone"]] += cnt

        sp_ids = [sp["Species_Individual"] for sp, _, _ in resolved_list]
        inhabitant_profiles = [(sp["Species_Individual"], prof) for sp, _, prof in resolved_list]

        engine_mode, inferred = self._run_pellet_on_ephemeral_tank(
            species_ids=sp_ids,
            volume_l=volume_l,
            total_bioload=total_bioload,
            panjang_cm=tank_len,
            lebar_cm=tank_wid,
            filter_id=filter_id,
            hardscape_ids=hardscape_ids,
            water_source_id=water_source_id,
            room_condition_id=room_condition_id,
            lighting_id=lighting_id,
            co2_id=co2_id,
            light_hours=light_hours_per_day,
            inhabitant_profiles=inhabitant_profiles,
        )

        warnings: List[Dict[str, Any]] = []
        recommendations: List[Dict[str, Any]] = []
        traces: List[RuleTraceItem] = []

        f_power, f_label = self.filter_power_map.get(filter_id, (6, filter_id))
        light_cls, light_lbl = self.light_class_map.get(lighting_id, ("Lampu_Medium_Light", lighting_id))
        co2_cls, co2_lbl = self.co2_class_map.get(co2_id, ("Tanpa_CO2", co2_id))
        ws_info = self.water_sources.get(water_source_id)

        if engine_mode == "OWLREADY2_PELLET_REASONER":
            anomalies = set(inferred.get("anomalies", []))
            predation_pairs = set(inferred.get("predation_pairs", []))
            incompatible_pairs = set(inferred.get("incompatible_pairs", []))
            tank_classes = set(inferred.get("inferred_tank_classes", []))
            sp_classes_map = inferred.get("inferred_species_classes", {})

            # 1. Predasi Langsung vs Predasi Saat Dewasa (dari relasi preysOn & triggersAnomaly Pellet)
            for sp1, _, prof1 in resolved_list:
                for sp2, _, prof2 in resolved_list:
                    id1, id2 = sp1["Species_Individual"], sp2["Species_Individual"]
                    if id1 == id2 or (id1, id2) not in predation_pairs:
                        continue
                    if prof1["current_size_cm"] >= 2.0 * prof2["current_size_cm"]:
                        warnings.append(format_warning(
                            code="Alert_Predation_Risk",
                            severity="HIGH",
                            title="Risiko Predasi Langsung",
                            message=(
                                f"{sp1['Common_Name_ID']} fase {prof1['stage_label']} (~{self._format_number(prof1['current_size_cm'])} cm) "
                                f"bersifat karnivora dan berukuran jauh lebih besar dari {sp2['Common_Name_ID']} "
                                f"(~{self._format_number(prof2['current_size_cm'])} cm), sehingga berisiko langsung memangsanya."
                            ),
                        ))
                        traces.append(RuleTraceItem(
                            rule_id="Rule_01B_ActiveStage_Immediate_Predation",
                            inference_type="PELLET_SROIQD_SWRL",
                            task_domain="Task 1: Ekosistem Ideal",
                            premises_matched=[
                                f"hasDietType({id1}) = 'carnivore'",
                                f"hasActiveSizeCm({id1}) = {self._format_number(prof1['current_size_cm'])} cm >= 2x {self._format_number(prof2['current_size_cm'])} cm",
                                "PropertyChain: hasInhabitant o preysOn -> hasPredationVictimInTank",
                            ],
                            inferred_conclusion=f"preysOn({id1}, {id2}) & triggersAnomaly(Alert_Predation_Risk)",
                            actionable_directive=f"Pisahkan {sp1['Common_Name_ID']} dari {sp2['Common_Name_ID']}.",
                        ))
                    else:
                        warnings.append(format_warning(
                            code="Alert_Future_Predation_Risk",
                            severity="MEDIUM",
                            title="Risiko Predasi Saat Tumbuh Besar",
                            message=(
                                f"Saat ini ukuran {sp1['Common_Name_ID']} masih relatif seimbang dengan {sp2['Common_Name_ID']}, "
                                f"tetapi ketika dewasa ({self._format_number(prof1['adult_size_cm'])} cm) ia akan memangsa {sp2['Common_Name_ID']} "
                                f"({self._format_number(prof2['adult_size_cm'])} cm). Siapkan tangki terpisah sebelum memasuki fase remaja."
                            ),
                        ))
                        traces.append(RuleTraceItem(
                            rule_id="Rule_01_Predation_Risk",
                            inference_type="PELLET_SROIQD_SWRL",
                            task_domain="Task 1: Ekosistem Ideal",
                            premises_matched=[
                                f"hasMaxSizeCm({id1}) = {self._format_number(prof1['adult_size_cm'])} cm >= 2x {self._format_number(prof2['adult_size_cm'])} cm",
                                "PropertyChain: hasInhabitant o preysOn -> hasPredationVictimInTank",
                            ],
                            inferred_conclusion=f"preysOn({id1}, {id2}) & triggersAnomaly(Alert_Future_Predation_Risk)",
                            actionable_directive="Rencanakan pemisahan tangki sebelum ikan karnivora beranjak dewasa.",
                        ))

            # 2. Konflik Temperamen (dari relasi simetris incompatibleWith & Alert_Aggression_Incompatibility Pellet)
            if "Alert_Aggression_Incompatibility" in anomalies:
                for sp1, _, _ in resolved_list:
                    for sp2, _, _ in resolved_list:
                        id1, id2 = sp1["Species_Individual"], sp2["Species_Individual"]
                        if id1 == id2:
                            continue
                        if sp1["temperament"] == "aggressive" and sp2["temperament"] == "peaceful" and (id1, id2) in incompatible_pairs:
                            warnings.append(format_warning(
                                code="Alert_Aggression_Incompatibility",
                                severity="HIGH",
                                title="Konflik Temperamen Ikan",
                                message=(
                                    f"{sp1['Common_Name_ID']} bersifat agresif dan teritorial, sehingga tidak aman digabung "
                                    f"dengan {sp2['Common_Name_ID']} yang karakternya damai."
                                ),
                            ))
                            traces.append(RuleTraceItem(
                                rule_id="Rule_02_Aggression_Incompatibility",
                                inference_type="PELLET_SROIQD_SWRL",
                                task_domain="Task 1: Ekosistem Ideal",
                                premises_matched=[
                                    f"hasTemperament({id1}) = 'aggressive'",
                                    f"hasTemperament({id2}) = 'peaceful'",
                                ],
                                inferred_conclusion=f"incompatibleWith({id1}, {id2}) & triggersAnomaly(Alert_Aggression_Incompatibility)",
                                actionable_directive=f"Pelihara {sp1['Common_Name_ID']} secara soliter atau di tangki khusus.",
                            ))

            # 3. Dual-Horizon Volume & Ecological Footprint (dari Alert_Undersized_Tank, Alert_Footprint_Too_Narrow, Alert_Future_Tank_Upgrade Pellet)
            for sp, _, prof in resolved_list:
                sp_id = sp["Species_Individual"]
                curr_min_v = prof["current_min_tank_l"]
                adult_min_v = prof["adult_min_tank_l"]
                curr_min_l = prof["current_min_length_cm"]
                curr_min_w = prof["current_min_width_cm"]
                adult_min_l = prof["adult_min_length_cm"]
                adult_min_w = prof["adult_min_width_cm"]

                if "Alert_Undersized_Tank" in anomalies and volume_l < curr_min_v:
                    warnings.append(format_warning(
                        code="Alert_Undersized_Tank",
                        severity="HIGH",
                        title="Volume Akuarium Terlalu Kecil Saat Ini",
                        message=(
                            f"Volume akuarium Anda ({vol_str} liter) belum mencukupi untuk {sp['Common_Name_ID']} "
                            f"fase {prof['stage_label']} (~{self._format_number(prof['current_size_cm'])} cm) yang membutuhkan minimal "
                            f"{curr_min_v:.0f} liter (saran dimensi {curr_min_l:.0f} x {curr_min_w:.0f} cm)."
                        ),
                    ))
                    traces.append(RuleTraceItem(
                        rule_id="Rule_03A_ActiveStage_Undersized_Tank",
                        inference_type="PELLET_SROIQD_SWRL",
                        task_domain="Task 1: Ekosistem Ideal",
                        premises_matched=[
                            f"hasTankVolumeL = {vol_str} L",
                            f"hasActiveMinTankL({sp_id}, {prof['stage']}) = {curr_min_v:.0f} L",
                        ],
                        inferred_conclusion="triggersAnomaly(Alert_Undersized_Tank)",
                        actionable_directive=f"Gunakan akuarium minimal {curr_min_v:.0f} liter atau ganti spesies ikan nano.",
                    ))
                elif "Alert_Footprint_Too_Narrow" in anomalies and (tank_len < curr_min_l or tank_wid < curr_min_w):
                    warnings.append(format_warning(
                        code="Alert_Footprint_Too_Narrow",
                        severity="HIGH",
                        title="Dimensi Dasar Akuarium Terlalu Sempit",
                        message=(
                            f"Meskipun volume air ({vol_str} liter) terlihat mencukupi, ukuran dasar akuarium Anda "
                            f"({tank_len:.0f} x {tank_wid:.0f} cm) terlalu sempit untuk ruang renang {sp['Common_Name_ID']} "
                            f"fase {prof['stage_label']} (butuh minimal panjang {curr_min_l:.0f} cm x lebar {curr_min_w:.0f} cm)."
                        ),
                    ))
                    traces.append(RuleTraceItem(
                        rule_id="Rule_03B_Footprint_Length_Check",
                        inference_type="PELLET_SROIQD_SWRL",
                        task_domain="Task 1: Ekosistem Ideal",
                        premises_matched=[
                            f"Tank footprint = {tank_len:.0f} x {tank_wid:.0f} cm",
                            f"hasActiveMinLengthCm/WidthCm({sp_id}, {prof['stage']}) = {curr_min_l:.0f} x {curr_min_w:.0f} cm",
                        ],
                        inferred_conclusion="triggersAnomaly(Alert_Footprint_Too_Narrow)",
                        actionable_directive="Pilih akuarium yang lebih memanjang horizontal dibanding terlalu tinggi.",
                    ))
                elif "Alert_Future_Tank_Upgrade" in anomalies and prof["stage"] != "dewasa" and (volume_l < adult_min_v or tank_len < adult_min_l):
                    warnings.append(format_warning(
                        code="Alert_Future_Tank_Upgrade",
                        severity="MEDIUM",
                        title="Layak Sementara — Siapkan Upgrade Saat Dewasa",
                        message=(
                            f"Akuarium {vol_str} liter ({tank_len:.0f} x {tank_wid:.0f} cm) sudah layak sebagai tangki "
                            f"pembesaran sementara untuk {sp['Common_Name_ID']} fase {prof['stage_label']}. Namun saat "
                            f"dewasa (~{self._format_number(prof['adult_size_cm'])} cm), ikan ini akan memerlukan akuarium minimal "
                            f"{adult_min_v:.0f} liter ({adult_min_l:.0f} x {adult_min_w:.0f} cm)."
                        ),
                    ))
                    recommendations.append({
                        "category": "Perencanaan Jangka Panjang",
                        "title": f"Rencana Upgrade Tangki untuk {sp['Common_Name_ID']}",
                        "detail": (
                            f"Gunakan akuarium saat ini untuk tahap pembesaran (grow-out), lalu jadwalkan pemindahan "
                            f"ke tangki minimal {adult_min_v:.0f} liter ({adult_min_l:.0f} x {adult_min_w:.0f} cm) sebelum ikan mencapai ukuran dewasa."
                        ),
                    })
                    traces.append(RuleTraceItem(
                        rule_id="Rule_03_Undersized_Tank",
                        inference_type="PELLET_SROIQD_SWRL",
                        task_domain="Task 1: Ekosistem Ideal",
                        premises_matched=[
                            f"Saat ini ({prof['stage']}) terpenuhi: {vol_str} L >= {curr_min_v:.0f} L",
                            f"hasMinTankSizeL({sp_id}) fase dewasa = {adult_min_v:.0f} L ({adult_min_l:.0f} x {adult_min_w:.0f} cm)",
                        ],
                        inferred_conclusion="triggersAnomaly(Alert_Future_Tank_Upgrade)",
                        actionable_directive="Rencanakan upgrade tangki seiring pertumbuhan ikan.",
                    ))

            # 4. Bioload vs Filter Power (dari Alert_Filter_Overload_Bioload Pellet)
            if "Alert_Filter_Overload_Bioload" in anomalies:
                warnings.append(format_warning(
                    code="Alert_Filter_Overload_Bioload",
                    severity="MEDIUM",
                    title="Kapasitas Filter Belum Seimbang dengan Populasi",
                    message=(
                        f"Estimasi beban kotoran ikan saat ini (skor {total_bioload}) melebihi kapasitas {f_label} "
                        f"(daya filtrasi {f_power}). Air berisiko cepat keruh dan memicu lonjakan amonia."
                    ),
                ))
                recommendations.append({
                    "category": "Sistem Filtrasi",
                    "title": "Tingkatkan Kapasitas Filter dan Media Biologis",
                    "detail": (
                        "Pilih filter dengan sirkulasi lebih besar (seperti Filter Gantung HOB, Top Filter, atau Canister) "
                        "dan isi ruang filternya dengan kombinasi kapas mekanis serta media biologis (bio-ring atau batu apung)."
                    ),
                })
                traces.append(RuleTraceItem(
                    rule_id="Rule_04_Bioload_Filter_Overload",
                    inference_type="PELLET_SROIQD_SWRL",
                    task_domain="Task 1: Ekosistem Ideal",
                    premises_matched=[
                        f"hasTotalBioload = {total_bioload}",
                        f"hasFiltrationPower({filter_id}) = {f_power}",
                    ],
                    inferred_conclusion="triggersAnomaly(Alert_Filter_Overload_Bioload)",
                    actionable_directive="Kurangi populasi ikan atau tingkatkan tipe filter.",
                ))

            # 5 & 6. Konflik Hardscape vs Kelas SROIQ(D) AcidophilicBiota / AlkaliphilicBiota
            if "Alert_PH_Hardscape_Conflict" in anomalies:
                for h_id in hardscape_ids:
                    shift, h_label = self.hardscape_shift_map.get(h_id, ("neutral", h_id))
                    if shift == "alkaline":
                        for sp, _, _ in resolved_list:
                            sp_id = sp["Species_Individual"]
                            if "AcidophilicBiota" in sp_classes_map.get(sp_id, []) or float(sp["max_pH"]) < 7.0:
                                warnings.append(format_warning(
                                    code="Alert_PH_Hardscape_Conflict",
                                    severity="MEDIUM",
                                    title="Dekorasi Membuat Air Terlalu Basa",
                                    message=(
                                        f"{h_label} cenderung menaikkan keasaman ke arah basa, kurang cocok untuk "
                                        f"{sp['Common_Name_ID']} yang lebih nyaman di air sedikit asam."
                                    ),
                                ))
                                traces.append(RuleTraceItem(
                                    rule_id="Rule_05_Alkaline_Hardscape_Conflict",
                                    inference_type="PELLET_SROIQD_SWRL",
                                    task_domain="Task 1: Ekosistem Ideal",
                                    premises_matched=[
                                        f"hasHardscape = {h_id} (Hardscape_Alkalin)",
                                        f"SROIQ(D) Class: {sp_id} rdf:type AcidophilicBiota (hasMaxPH < 7.0)",
                                    ],
                                    inferred_conclusion="triggersAnomaly(Alert_PH_Hardscape_Conflict)",
                                    actionable_directive=f"Ganti {h_label} dengan kayu rasamala, daun ketapang, atau batu lava rock netral.",
                                ))
                    elif shift == "acidic":
                        for sp, _, _ in resolved_list:
                            sp_id = sp["Species_Individual"]
                            if "AlkaliphilicBiota" in sp_classes_map.get(sp_id, []) or float(sp["min_pH"]) > 7.2:
                                warnings.append(format_warning(
                                    code="Alert_PH_Hardscape_Conflict",
                                    severity="MEDIUM",
                                    title="Dekorasi Membuat Air Terlalu Asam",
                                    message=(
                                        f"{h_label} cenderung menurunkan keasaman air, kurang sesuai bagi "
                                        f"{sp['Common_Name_ID']} yang menyukai air cenderung basa."
                                    ),
                                ))
                                traces.append(RuleTraceItem(
                                    rule_id="Rule_06_Acidic_Hardscape_Conflict",
                                    inference_type="PELLET_SROIQD_SWRL",
                                    task_domain="Task 1: Ekosistem Ideal",
                                    premises_matched=[
                                        f"hasHardscape = {h_id} (Hardscape_Asam)",
                                        f"SROIQ(D) Class: {sp_id} rdf:type AlkaliphilicBiota (hasMinPH > 7.2)",
                                    ],
                                    inferred_conclusion="triggersAnomaly(Alert_PH_Hardscape_Conflict)",
                                    actionable_directive=f"Kurangi penggunaan {h_label} atau imbangi dengan sedikit karang jahe di ruang filter.",
                                ))

            # 7. Konflik Suhu Antar-Spesies (dari Alert_Temperature_Mismatch Pellet)
            if "Alert_Temperature_Mismatch" in anomalies:
                for sp1, _, _ in resolved_list:
                    for sp2, _, _ in resolved_list:
                        if sp1["Species_Individual"] == sp2["Species_Individual"]:
                            continue
                        if float(sp1["max_temp_C"]) < float(sp2["min_temp_C"]):
                            warnings.append(format_warning(
                                code="Alert_Temperature_Mismatch",
                                severity="HIGH",
                                title="Kebutuhan Suhu Antar-Spesies Bertolak Belakang",
                                message=(
                                    f"{sp1['Common_Name_ID']} menyukai air sejuk ({self._format_number(sp1['min_temp_C'])}–{self._format_number(sp1['max_temp_C'])}°C), "
                                    f"sedangkan {sp2['Common_Name_ID']} membutuhkan air hangat ({self._format_number(sp2['min_temp_C'])}–{self._format_number(sp2['max_temp_C'])}°C)."
                                ),
                            ))
                            traces.append(RuleTraceItem(
                                rule_id="Rule_07_Temperature_Mismatch",
                                inference_type="PELLET_SROIQD_SWRL",
                                task_domain="Task 1: Ekosistem Ideal",
                                premises_matched=[
                                    f"hasMaxTempC({sp1['Species_Individual']}) = {self._format_number(sp1['max_temp_C'])}°C",
                                    f"hasMinTempC({sp2['Species_Individual']}) = {self._format_number(sp2['min_temp_C'])}°C",
                                ],
                                inferred_conclusion="triggersAnomaly(Alert_Temperature_Mismatch)",
                                actionable_directive="Jangan gabungkan ikan air sejuk dengan ikan tropis hangat dalam satu akuarium.",
                            ))

            # 8. Risiko Klorin PDAM (dari Alert_Risiko_Klorin_Kaporit & recommendsEquipment Pellet)
            if "Alert_Risiko_Klorin_Kaporit" in anomalies and ws_info:
                warnings.append(format_warning(
                    code="Alert_Risiko_Klorin_Kaporit",
                    severity="HIGH",
                    title="Bahaya Klorin pada Air PDAM Langsung",
                    message=(
                        "Air keran PDAM mengandung kaporit/klorin yang dapat merusak insang ikan dan mematikan "
                        "bakteri pengurai amonia jika langsung digunakan tanpa pengendapan."
                    ),
                ))
                recommendations.append({
                    "category": "Persiapan Air Awal",
                    "title": "Netralisir Klorin Sebelum Ikan Masuk",
                    "detail": ws_info["mitigation"],
                })
                traces.append(RuleTraceItem(
                    rule_id="Rule_08_Proxy_PDAM_Chlorine_Risk",
                    inference_type="PELLET_SROIQD_SWRL",
                    task_domain="Task 1: Ekosistem Ideal",
                    premises_matched=[f"hasWaterSource = {water_source_id}"],
                    inferred_conclusion="triggersAnomaly(Alert_Risiko_Klorin_Kaporit) & recommendsEquipment(Obat_Anti_Klorin)",
                    actionable_directive=ws_info["mitigation"],
                ))
            elif ws_info:
                recommendations.append({
                    "category": "Persiapan Air Awal",
                    "title": "Panduan Persiapan Sumber Air",
                    "detail": ws_info["mitigation"],
                })

            # 9 & 10. Proksi Suhu Ruangan AC / Panas Matahari (dari kelas SROIQ(D) TropicalWarmBiota / CoolWaterBiota)
            if "Alert_Suhu_Dingin_AC" in anomalies:
                warm_fish = [
                    sp["Common_Name_ID"]
                    for sp, _, _ in resolved_list
                    if "TropicalWarmBiota" in sp_classes_map.get(sp["Species_Individual"], []) or float(sp["min_temp_C"]) >= 24.0
                ]
                warnings.append(format_warning(
                    code="Alert_Suhu_Dingin_AC",
                    severity="MEDIUM",
                    title="Suhu Ruangan AC Terlalu Dingin bagi Ikan Tropis",
                    message=(
                        f"Ruangan ber-AC rutin membuat air menjadi terlalu dingin untuk {', '.join(warm_fish)}, "
                        "yang dapat menurunkan nafsu makan serta memicu bintik putih (white spot)."
                    ),
                ))
                recommendations.append({
                    "category": "Pengaturan Suhu Tanpa Termometer",
                    "title": "Pasang Heater Otomatis di Suhu 26°C",
                    "detail": "Gunakan heater otomatis 50–100 Watt agar suhu air tetap hangat dan stabil sepanjang hari meskipun AC menyala.",
                })
                traces.append(RuleTraceItem(
                    rule_id="Rule_09_Proxy_AC_Room_Cold_Risk",
                    inference_type="PELLET_SROIQD_SWRL",
                    task_domain="Task 1: Ekosistem Ideal",
                    premises_matched=[
                        "hasRoomCondition = Ruang_Ber_AC",
                        f"SROIQ(D) Class: {', '.join(warm_fish)} rdf:type TropicalWarmBiota (hasMinTempC >= 24.0°C)",
                    ],
                    inferred_conclusion="triggersAnomaly(Alert_Suhu_Dingin_AC) & recommendsEquipment(Heater_Akuarium)",
                    actionable_directive="Pasang heater otomatis pada akuarium.",
                ))

            if "Alert_Suhu_Terlalu_Panas" in anomalies:
                cool_fish = [
                    sp["Common_Name_ID"]
                    for sp, _, _ in resolved_list
                    if "CoolWaterBiota" in sp_classes_map.get(sp["Species_Individual"], []) or float(sp["max_temp_C"]) <= 25.0
                ]
                warnings.append(format_warning(
                    code="Alert_Suhu_Terlalu_Panas",
                    severity="HIGH",
                    title="Paparan Panas Berlebih bagi Ikan Air Sejuk",
                    message=(
                        f"Penempatan tangki di ruangan panas atau terkena matahari langsung berisiko "
                        f"memicu stres panas bagi {', '.join(cool_fish)}."
                    ),
                ))
                traces.append(RuleTraceItem(
                    rule_id="Rule_10_Proxy_Hot_Sunlight_Risk",
                    inference_type="PELLET_SROIQD_SWRL",
                    task_domain="Task 1: Ekosistem Ideal",
                    premises_matched=[
                        "hasRoomCondition = Ruang_Panas_Matahari",
                        f"SROIQ(D) Class: {', '.join(cool_fish)} rdf:type CoolWaterBiota (hasMaxTempC <= 25.0°C)",
                    ],
                    inferred_conclusion="triggersAnomaly(Alert_Suhu_Terlalu_Panas)",
                    actionable_directive="Pindahkan tangki ke sudut yang teduh jauh dari sinar matahari langsung.",
                ))

            # 11 & 12. Risiko Alga (dari Alert_Algae_Bloom_HighLight_NoCO2 & kelas OverlitTank Pellet)
            if "Alert_Algae_Bloom_HighLight_NoCO2" in anomalies or room_condition_id == "Ruang_Panas_Matahari":
                is_overlit = "OverlitTank" in tank_classes
                rule_used = "Rule_12_Algae_Bloom_LongLightHours" if is_overlit else "Rule_11_Algae_Bloom_HighLight_NoCO2"
                warnings.append(format_warning(
                    code="Alert_Algae_Bloom_HighLight_NoCO2",
                    severity="MEDIUM",
                    title="Risiko Kaca dan Air Cepat Berlumut (Alga)",
                    message="Kombinasi cahaya terlalu kuat atau menyala terlalu lama tanpa suplai CO2 memicu pertumbuhan alga hijau dan cokelat secara cepat.",
                ))
                recommendations.append({
                    "category": "Keseimbangan Cahaya",
                    "title": "Batasi Durasi Lampu 6–8 Jam per Hari",
                    "detail": "Gunakan timer stopkontak otomatis agar durasi lampu konsisten 6–8 jam per hari dan jauhkan akuarium dari jendela matahari langsung.",
                })
                traces.append(RuleTraceItem(
                    rule_id=rule_used,
                    inference_type="PELLET_SROIQD_SWRL",
                    task_domain="Task 1: Ekosistem Ideal",
                    premises_matched=[
                        f"Lighting = {light_lbl}, CO2 = {co2_lbl}",
                        f"hasLightHoursPerDay = {light_hours_per_day} jam" + (" (SROIQ(D) OverlitTank)" if is_overlit else ""),
                    ],
                    inferred_conclusion="triggersAnomaly(Alert_Algae_Bloom_HighLight_NoCO2)",
                    actionable_directive="Kurangi durasi lampu ke 6-8 jam/hari.",
                ))
        else:
            # --- FALLBACK DETERMINISTIK JIKA JVM / PELLET TIDAK TERSEDIA ---
            for sp1, _, prof1 in resolved_list:
                for sp2, _, prof2 in resolved_list:
                    if sp1["Species_Individual"] == sp2["Species_Individual"] or sp1["dietType"] != "carnivore":
                        continue
                    if prof1["current_size_cm"] >= 2.0 * prof2["current_size_cm"]:
                        warnings.append(format_warning(
                            code="Alert_Predation_Risk",
                            severity="HIGH",
                            title="Risiko Predasi Langsung",
                            message=(
                                f"{sp1['Common_Name_ID']} fase {prof1['stage_label']} (~{self._format_number(prof1['current_size_cm'])} cm) "
                                f"bersifat karnivora dan berukuran jauh lebih besar dari {sp2['Common_Name_ID']} "
                                f"(~{self._format_number(prof2['current_size_cm'])} cm), sehingga berisiko langsung memangsanya."
                            ),
                        ))
                        traces.append(RuleTraceItem(
                            rule_id="Rule_01B_ActiveStage_Immediate_Predation",
                            inference_type="FORWARD_CHAINING",
                            task_domain="Task 1: Ekosistem Ideal",
                            premises_matched=[
                                f"hasDietType({sp1['Species_Individual']}) = 'carnivore'",
                                f"currentSize({prof1['stage']}) = {self._format_number(prof1['current_size_cm'])} cm >= 2x {self._format_number(prof2['current_size_cm'])} cm",
                            ],
                            inferred_conclusion=f"preysOn({sp1['Species_Individual']}, {sp2['Species_Individual']})",
                            actionable_directive=f"Pisahkan {sp1['Common_Name_ID']} dari {sp2['Common_Name_ID']}.",
                        ))
                    elif prof1["adult_size_cm"] >= 2.0 * prof2["adult_size_cm"]:
                        warnings.append(format_warning(
                            code="Alert_Future_Predation_Risk",
                            severity="MEDIUM",
                            title="Risiko Predasi Saat Tumbuh Besar",
                            message=(
                                f"Saat ini ukuran {sp1['Common_Name_ID']} masih relatif seimbang dengan {sp2['Common_Name_ID']}, "
                                f"tetapi ketika dewasa ({self._format_number(prof1['adult_size_cm'])} cm) ia akan memangsa {sp2['Common_Name_ID']} "
                                f"({self._format_number(prof2['adult_size_cm'])} cm). Siapkan tangki terpisah sebelum memasuki fase remaja."
                            ),
                        ))
                        traces.append(RuleTraceItem(
                            rule_id="Rule_01_Predation_Risk",
                            inference_type="FORWARD_CHAINING",
                            task_domain="Task 1: Ekosistem Ideal",
                            premises_matched=[
                                f"adultSize({sp1['Species_Individual']}) = {self._format_number(prof1['adult_size_cm'])} cm >= 2x {self._format_number(prof2['adult_size_cm'])} cm",
                            ],
                            inferred_conclusion="triggersAnomaly(Alert_Future_Predation_Risk)",
                            actionable_directive="Rencanakan pemisahan tangki sebelum ikan karnivora beranjak dewasa.",
                        ))

            for sp1, _, _ in resolved_list:
                for sp2, _, _ in resolved_list:
                    if sp1["Species_Individual"] == sp2["Species_Individual"]:
                        continue
                    if sp1["temperament"] == "aggressive" and sp2["temperament"] == "peaceful":
                        warnings.append(format_warning(
                            code="Alert_Aggression_Incompatibility",
                            severity="HIGH",
                            title="Konflik Temperamen Ikan",
                            message=(
                                f"{sp1['Common_Name_ID']} bersifat agresif dan teritorial, sehingga tidak aman digabung "
                                f"dengan {sp2['Common_Name_ID']} yang karakternya damai."
                            ),
                        ))
                        traces.append(RuleTraceItem(
                            rule_id="Rule_02_Aggression_Incompatibility",
                            inference_type="FORWARD_CHAINING",
                            task_domain="Task 1: Ekosistem Ideal",
                            premises_matched=[
                                f"hasTemperament({sp1['Species_Individual']}) = 'aggressive'",
                                f"hasTemperament({sp2['Species_Individual']}) = 'peaceful'",
                            ],
                            inferred_conclusion=f"incompatibleWith({sp1['Species_Individual']}, {sp2['Species_Individual']})",
                            actionable_directive=f"Pelihara {sp1['Common_Name_ID']} secara soliter atau di tangki khusus.",
                        ))

            for sp, _, prof in resolved_list:
                curr_min_v = prof["current_min_tank_l"]
                adult_min_v = prof["adult_min_tank_l"]
                curr_min_l = prof["current_min_length_cm"]
                curr_min_w = prof["current_min_width_cm"]
                adult_min_l = prof["adult_min_length_cm"]
                adult_min_w = prof["adult_min_width_cm"]

                if volume_l < curr_min_v:
                    warnings.append(format_warning(
                        code="Alert_Undersized_Tank",
                        severity="HIGH",
                        title="Volume Akuarium Terlalu Kecil Saat Ini",
                        message=(
                            f"Volume akuarium Anda ({vol_str} liter) belum mencukupi untuk {sp['Common_Name_ID']} "
                            f"fase {prof['stage_label']} (~{self._format_number(prof['current_size_cm'])} cm) yang membutuhkan minimal "
                            f"{curr_min_v:.0f} liter (saran dimensi {curr_min_l:.0f} x {curr_min_w:.0f} cm)."
                        ),
                    ))
                    traces.append(RuleTraceItem(
                        rule_id="Rule_03A_ActiveStage_Undersized_Tank",
                        inference_type="FORWARD_CHAINING",
                        task_domain="Task 1: Ekosistem Ideal",
                        premises_matched=[f"hasTankVolumeL = {vol_str} L", f"currentMinTank = {curr_min_v:.0f} L"],
                        inferred_conclusion="triggersAnomaly(Alert_Undersized_Tank)",
                        actionable_directive=f"Gunakan akuarium minimal {curr_min_v:.0f} liter atau ganti spesies ikan nano.",
                    ))
                elif tank_len < curr_min_l or tank_wid < curr_min_w:
                    warnings.append(format_warning(
                        code="Alert_Footprint_Too_Narrow",
                        severity="HIGH",
                        title="Dimensi Dasar Akuarium Terlalu Sempit",
                        message=(
                            f"Meskipun volume air ({vol_str} liter) terlihat mencukupi, ukuran dasar akuarium Anda "
                            f"({tank_len:.0f} x {tank_wid:.0f} cm) terlalu sempit untuk ruang renang {sp['Common_Name_ID']} "
                            f"fase {prof['stage_label']} (butuh minimal panjang {curr_min_l:.0f} cm x lebar {curr_min_w:.0f} cm)."
                        ),
                    ))
                    traces.append(RuleTraceItem(
                        rule_id="Rule_03B_Footprint_Length_Check",
                        inference_type="FORWARD_CHAINING",
                        task_domain="Task 1: Ekosistem Ideal",
                        premises_matched=[f"Tank footprint = {tank_len:.0f} x {tank_wid:.0f} cm"],
                        inferred_conclusion="triggersAnomaly(Alert_Footprint_Too_Narrow)",
                        actionable_directive="Pilih akuarium yang lebih memanjang horizontal dibanding terlalu tinggi.",
                    ))
                elif prof["stage"] != "dewasa" and (volume_l < adult_min_v or tank_len < adult_min_l):
                    warnings.append(format_warning(
                        code="Alert_Future_Tank_Upgrade",
                        severity="MEDIUM",
                        title="Layak Sementara — Siapkan Upgrade Saat Dewasa",
                        message=(
                            f"Akuarium {vol_str} liter ({tank_len:.0f} x {tank_wid:.0f} cm) sudah layak sebagai tangki "
                            f"pembesaran sementara untuk {sp['Common_Name_ID']} fase {prof['stage_label']}. Namun saat "
                            f"dewasa (~{self._format_number(prof['adult_size_cm'])} cm), ikan ini akan memerlukan akuarium minimal "
                            f"{adult_min_v:.0f} liter ({adult_min_l:.0f} x {adult_min_w:.0f} cm)."
                        ),
                    ))
                    recommendations.append({
                        "category": "Perencanaan Jangka Panjang",
                        "title": f"Rencana Upgrade Tangki untuk {sp['Common_Name_ID']}",
                        "detail": (
                            f"Gunakan akuarium saat ini untuk tahap pembesaran (grow-out), lalu jadwalkan pemindahan "
                            f"ke tangki minimal {adult_min_v:.0f} liter ({adult_min_l:.0f} x {adult_min_w:.0f} cm) sebelum ikan mencapai ukuran dewasa."
                        ),
                    })
                    traces.append(RuleTraceItem(
                        rule_id="Rule_03_Undersized_Tank",
                        inference_type="FORWARD_CHAINING",
                        task_domain="Task 1: Ekosistem Ideal",
                        premises_matched=[f"Saat ini ({prof['stage']}) terpenuhi: {vol_str} L >= {curr_min_v:.0f} L"],
                        inferred_conclusion="triggersAnomaly(Alert_Future_Tank_Upgrade)",
                        actionable_directive="Rencanakan upgrade tangki seiring pertumbuhan ikan.",
                    ))

            if total_bioload > f_power:
                warnings.append(format_warning(
                    code="Alert_Filter_Overload_Bioload",
                    severity="MEDIUM",
                    title="Kapasitas Filter Belum Seimbang dengan Populasi",
                    message=(
                        f"Estimasi beban kotoran ikan saat ini (skor {total_bioload}) melebihi kapasitas {f_label} "
                        f"(daya filtrasi {f_power}). Air berisiko cepat keruh dan memicu lonjakan amonia."
                    ),
                ))
                recommendations.append({
                    "category": "Sistem Filtrasi",
                    "title": "Tingkatkan Kapasitas Filter dan Media Biologis",
                    "detail": (
                        "Pilih filter dengan sirkulasi lebih besar (seperti Filter Gantung HOB, Top Filter, atau Canister) "
                        "dan isi ruang filternya dengan kombinasi kapas mekanis serta media biologis (bio-ring atau batu apung)."
                    ),
                })

            for h_id in hardscape_ids:
                shift, h_label = self.hardscape_shift_map.get(h_id, ("neutral", h_id))
                if shift == "alkaline":
                    for sp, _, _ in resolved_list:
                        if float(sp["max_pH"]) < 7.0:
                            warnings.append(format_warning(
                                code="Alert_PH_Hardscape_Conflict",
                                severity="MEDIUM",
                                title="Dekorasi Membuat Air Terlalu Basa",
                                message=f"{h_label} cenderung menaikkan keasaman ke arah basa, kurang cocok untuk {sp['Common_Name_ID']}.",
                            ))
                elif shift == "acidic":
                    for sp, _, _ in resolved_list:
                        if float(sp["min_pH"]) > 7.2:
                            warnings.append(format_warning(
                                code="Alert_PH_Hardscape_Conflict",
                                severity="MEDIUM",
                                title="Dekorasi Membuat Air Terlalu Asam",
                                message=f"{h_label} cenderung menurunkan keasaman air, kurang sesuai bagi {sp['Common_Name_ID']}.",
                            ))

            if ws_info and ws_info.get("chlorine_risk"):
                warnings.append(format_warning(
                    code="Alert_Risiko_Klorin_Kaporit",
                    severity="HIGH",
                    title="Bahaya Klorin pada Air PDAM Langsung",
                    message="Air keran PDAM mengandung kaporit/klorin yang dapat merusak insang ikan.",
                ))
                recommendations.append({"category": "Persiapan Air Awal", "title": "Netralisir Klorin Sebelum Ikan Masuk", "detail": ws_info["mitigation"]})
            elif ws_info:
                recommendations.append({"category": "Persiapan Air Awal", "title": "Panduan Persiapan Sumber Air", "detail": ws_info["mitigation"]})

            if room_condition_id == "Ruang_Ber_AC":
                warm_fish = [sp["Common_Name_ID"] for sp, _, _ in resolved_list if float(sp["min_temp_C"]) >= 24.0]
                if warm_fish:
                    warnings.append(format_warning(
                        code="Alert_Suhu_Dingin_AC",
                        severity="MEDIUM",
                        title="Suhu Ruangan AC Terlalu Dingin bagi Ikan Tropis",
                        message=f"Ruangan ber-AC rutin membuat air menjadi terlalu dingin untuk {', '.join(warm_fish)}.",
                    ))
                    recommendations.append({
                        "category": "Pengaturan Suhu Tanpa Termometer",
                        "title": "Pasang Heater Otomatis di Suhu 26°C",
                        "detail": "Gunakan heater otomatis 50–100 Watt agar suhu air tetap hangat dan stabil sepanjang hari meskipun AC menyala.",
                    })

            if (light_cls == "Lampu_High_Light" and co2_cls == "Tanpa_CO2") or light_hours_per_day > 10 or room_condition_id == "Ruang_Panas_Matahari":
                warnings.append(format_warning(
                    code="Alert_Algae_Bloom_HighLight_NoCO2",
                    severity="MEDIUM",
                    title="Risiko Kaca dan Air Cepat Berlumut (Alga)",
                    message="Kombinasi cahaya terlalu kuat atau menyala terlalu lama tanpa suplai CO2 memicu pertumbuhan alga hijau dan cokelat secara cepat.",
                ))
                recommendations.append({
                    "category": "Keseimbangan Cahaya",
                    "title": "Batasi Durasi Lampu 6–8 Jam per Hari",
                    "detail": "Gunakan timer stopkontak otomatis agar durasi lampu konsisten 6–8 jam per hari.",
                })

        # Schooling & Hiding Spot Checks
        for sp, cnt, _ in resolved_list:
            s_min = int(sp["schoolingMin"])
            if s_min >= 4 and cnt < s_min:
                warnings.append(format_warning(
                    code="Alert_Schooling_Minimum",
                    severity="LOW",
                    title=f"Populasi Kawanan {sp['Common_Name_ID']} Kurang",
                    message=(
                        f"{sp['Common_Name_ID']} adalah ikan berkelompok yang idealnya dipelihara minimal "
                        f"{s_min} ekor (rencana Anda baru {cnt} ekor) agar tidak mudah stres atau pemalu."
                    ),
                ))

        has_shrimp_or_shy = any(sp["copperSensitivity"] or sp["swimmingZone"] == "bottom" for sp, _, _ in resolved_list)
        if has_shrimp_or_shy and not has_live_plants_or_shelter:
            recommendations.append({
                "category": "Dekorasi Pelindung",
                "title": "Tambahkan Tanaman Hidup atau Goa Persembunyian",
                "detail": "Udang hias dan ikan dasar membutuhkan tanaman moss atau goa kecil sebagai tempat berlindung agar tidak stres.",
            })

        has_channa = any(str(sp.get("Genus_Class", "")).lower() == "channa" for sp, _, _ in resolved_list)
        if has_channa:
            recommendations.append({
                "category": "Keamanan Khusus Genus Channa",
                "title": "Wajib Pasang Tutup Akuarium Rapat (Sisakan Ruang Udara)",
                "detail": (
                    "Ikan Channa dikenal sangat kuat melompat keluar akuarium dan mengambil oksigen langsung "
                    "dari permukaan. Pasang penutup kaca/jaring yang rapat tanpa celah, dan sisakan ruang udara "
                    "sekitar 3–5 cm di bawah tutup."
                ),
            })

        water_prep_step = (
            "Isi air bersih secara perlahan, lalu wajib tambahkan obat anti-klorin (deklorinator) dan bakteri starter sesuai takaran kemasan."
            if (ws_info and ws_info.get("chlorine_risk"))
            else "Isi air bersih secara perlahan, lalu tambahkan bakteri starter sesuai takaran kemasan (obat anti-klorin tidak wajib karena sumber air Anda sudah bebas klorin/diendapkan)."
        )

        recommendations.insert(0, {
            "category": "Panduan Setup Bertahap",
            "title": "Langkah Menyusun Ekosistem Akuarium dari Awal",
            "steps": clean_steps_list([
                f"Bilas pasir, substrat, dan dekorasi menggunakan air biasa tanpa sabun, lalu susun rapi di dalam akuarium ({vol_str} liter).",
                water_prep_step,
                f"Pasang dan nyalakan {f_label} (beserta heater jika diletakkan di ruang ber-AC) selama minimal 3–7 hari agar ekosistem air mulai matang.",
                "Masukkan ikan atau udang secara bertahap menggunakan metode aklimatisasi yang sesuai (lihat Modul 02 • Aklimatisasi).",
                "Atur lampu menyala 6–8 jam sehari dan berikan pakan secukupnya hingga habis dalam waktu 2 menit.",
            ]),
        })

        high_warns = [w for w in warnings if w["severity"] == "HIGH"]
        med_warns = [w for w in warnings if w["severity"] == "MEDIUM"]
        if high_warns:
            status = "BERISIKO_TINGGI"
            summary = f"Ditemukan {len(high_warns)} kendala penting yang perlu segera disesuaikan sebelum menyusun akuarium {vol_str} liter Anda."
        elif med_warns:
            status = "PERLU_PENYESUAIAN"
            summary = f"Rencana akuarium {vol_str} liter cukup baik untuk dijalankan, dengan {len(med_warns)} catatan penyesuaian agar ekosistem stabil jangka panjang."
        else:
            status = "IDEAL"
            summary = f"Rencana ekosistem akuarium {vol_str} liter Anda sudah seimbang, kompatibel, dan aman untuk pemula."

        bioload_pct = round((total_bioload / max(1, f_power)) * 100, 1)
        display_metrics = [
            {
                "label": "Estimasi Volume Air",
                "value": f"{vol_str} Liter",
                "subtext": f"Dimensi {tank_len:.0f} × {tank_wid:.0f} × {tinggi_cm:.0f} cm",
                "tone": "danger" if any(w["code"] in ("Alert_Undersized_Tank", "Alert_Footprint_Too_Narrow") for w in warnings) else (
                    "warning" if any(w["code"] == "Alert_Future_Tank_Upgrade" for w in warnings) else "good"
                ),
            },
            {
                "label": "Beban Filtrasi Saat Ini",
                "value": f"{bioload_pct:.0f}%",
                "subtext": f"Skor bioload {total_bioload} / daya filter {f_power}",
                "tone": "warning" if bioload_pct > 100 else "good",
            },
            {
                "label": "Total Penghuni",
                "value": f"{total_fish_count} Ekor",
                "subtext": f"{len(resolved_list)} jenis spesies",
                "tone": "neutral",
            },
            {
                "label": "Sebaran Lapisan Air",
                "value": f"Atas {zone_counts['top']} • Tengah {zone_counts['middle']} • Bawah {zone_counts['bottom']}",
                "subtext": "Keseimbangan zona renang",
                "tone": "neutral",
            },
        ]

        return {
            "engine_mode": engine_mode,
            "overall_status": status,
            "summary": summary,
            "display_metrics": display_metrics,
            "computed_metrics": {
                "tank_volume_liters": volume_l,
                "tank_footprint_cm": f"{tank_len:.0f}x{tank_wid:.0f}",
                "total_bioload_score": total_bioload,
                "filter_capacity_score": f_power,
                "bioload_utilization_pct": bioload_pct,
                "total_inhabitants": total_fish_count,
                "swimming_zone_distribution": zone_counts,
            },
            "warnings": warnings,
            "recommendations": recommendations,
            "reasoning_trace": traces,
        }

    def evaluate_task2_acclimation(
        self,
        species_ids: List[str],
        long_travel_time: bool = False,
        room_condition_id: str = "Ruang_Biasa_Sejuk",
    ) -> Dict[str, Any]:
        resolved = [self.resolve_species(s) for s in species_ids]
        resolved = [s for s in resolved if s is not None]
        sp_clean_ids = [s["Species_Individual"] for s in resolved]

        engine_mode, inferred = self._run_pellet_on_ephemeral_tank(
            species_ids=sp_clean_ids,
            volume_l=50.0,
            total_bioload=len(sp_clean_ids),
            room_condition_id=room_condition_id,
            long_travel_time=long_travel_time,
        )

        recommendations: List[Dict[str, Any]] = []
        warnings: List[Dict[str, Any]] = []
        traces: List[RuleTraceItem] = []

        pellet_acc_map = inferred.get("recommended_acclimation", {}) if engine_mode == "OWLREADY2_PELLET_REASONER" else {}

        for sp in resolved:
            sp_id = sp["Species_Individual"]
            sens = sp["osmoticSensitivity"]

            if engine_mode == "OWLREADY2_PELLET_REASONER" and pellet_acc_map.get(sp_id):
                # Ambil langsung hasil inferensi Pellet SWRL (Rule_13A/13B/13C)
                inferred_protos = pellet_acc_map[sp_id]
                proto_id = "Metode_Drip_Acclimation" if "Metode_Drip_Acclimation" in inferred_protos else inferred_protos[0]
                if sens == "medium" and long_travel_time:
                    proto_id = "Metode_Drip_Acclimation"
                    rule_id = "Rule_13C_Acclimation_Drip_LongTravel_Override"
                    inf_type = "PELLET_SROIQD_SWRL"
                elif proto_id == "Metode_Drip_Acclimation":
                    rule_id = "Rule_13A_Acclimation_Drip_HighSensitivity"
                    inf_type = "PELLET_SROIQD_SWRL"
                else:
                    rule_id = "Rule_13B_Acclimation_Floating_LowMedium"
                    inf_type = "PELLET_SROIQD_SWRL"
            else:
                use_drip = (sens == "high") or (sens == "medium" and long_travel_time)
                proto_id = "Metode_Drip_Acclimation" if use_drip else "Metode_Floating_Bag_Bertahap"
                rule_id = "Rule_13A_Acclimation_Drip_HighSensitivity" if sens == "high" else (
                    "Rule_13C_Acclimation_Drip_LongTravel_Override" if use_drip else "Rule_13B_Acclimation_Floating_LowMedium"
                )
                inf_type = "FORWARD_CHAINING"

            proto = self.acclimation_protocols[proto_id]
            sens_human = {"high": "Sensitif Tinggi", "medium": "Sensitif Sedang", "low": "Tangguh / Mudah Adaptasi"}.get(sens, sens)

            recommendations.append({
                "category": f"Aklimatisasi • {sens_human} (~{proto['duration_minutes']} menit)",
                "species_id": sp_id,
                "title": f"{sp['Common_Name_ID']} — {proto['label']}",
                "steps": clean_steps_list(proto["steps"]),
            })

            traces.append(RuleTraceItem(
                rule_id=rule_id,
                inference_type=inf_type,
                task_domain="Task 2: Aklimatisasi",
                premises_matched=[
                    f"Spesies = {sp['Common_Name_ID']} ({sp['Family_Class']})",
                    f"hasOsmoticSensitivity = '{sens}'",
                    f"hasLongTravelTime = {long_travel_time}",
                ],
                inferred_conclusion=f"recommendedAcclimation({sp_id}, {proto_id})",
                actionable_directive=f"Terapkan {proto['label']}.",
            ))

        warnings.append(format_warning(
            code="Rule_No_Store_Water",
            severity="MEDIUM",
            title="Jangan Tuang Air Kantong Toko ke Akuarium",
            message="Selalu serok ikan atau udang masuk ke akuarium lalu buang air bekas kantong toko agar parasit dan amonia perjalanan tidak mencemari tangki rumah.",
        ))

        if room_condition_id == "Ruang_Ber_AC":
            warnings.append(format_warning(
                code="Alert_Suhu_Dingin_AC",
                severity="MEDIUM",
                title="Perpanjang Tahap Penyesuaian Suhu (Ruang AC)",
                message="Ruangan ber-AC membuat air tangki lebih dingin daripada air kantong. Apungkan kantong tertutup minimal 20 menit sebelum membuka ikatannya.",
            ))

        drip_cnt = sum(1 for r in recommendations if "Drip" in r["title"])
        float_cnt = len(recommendations) - drip_cnt

        return {
            "engine_mode": engine_mode,
            "overall_status": "IDEAL",
            "summary": f"Protokol aklimatisasi telah disesuaikan untuk {len(resolved)} spesies berdasarkan tingkat kepekaan terhadap perubahan air.",
            "display_metrics": [
                {"label": "Biota Dievaluasi", "value": f"{len(resolved)} Jenis", "tone": "neutral"},
                {"label": "Metode Tetes Perlahan (Drip)", "value": f"{drip_cnt} Jenis", "tone": "warning" if drip_cnt else "neutral"},
                {"label": "Metode Apung Kantong", "value": f"{float_cnt} Jenis", "tone": "good"},
            ],
            "computed_metrics": {
                "species_evaluated": len(resolved),
                "drip_acclimation_count": drip_cnt,
                "floating_bag_count": float_cnt,
            },
            "warnings": warnings,
            "recommendations": recommendations,
            "reasoning_trace": traces,
        }

    def evaluate_task3_feeding(
        self,
        species_ids: List[str],
        fish_growth_stage: str = "dewasa",
        care_goal: str = "harian",
    ) -> Dict[str, Any]:
        resolved = [self.resolve_species(s) for s in species_ids]
        resolved = [s for s in resolved if s is not None]
        sp_clean_ids = [s["Species_Individual"] for s in resolved]

        engine_mode, inferred = self._run_pellet_on_ephemeral_tank(
            species_ids=sp_clean_ids,
            volume_l=60.0,
            total_bioload=len(sp_clean_ids),
        )

        recommendations: List[Dict[str, Any]] = []
        warnings: List[Dict[str, Any]] = []
        traces: List[RuleTraceItem] = []

        zones_present = set()
        zone_id_map = {"top": "Permukaan", "middle": "Tengah", "bottom": "Dasar"}
        diet_id_map = {"carnivore": "Karnivora", "herbivore": "Herbivora", "omnivore": "Omnivora"}

        pellet_feed_map = inferred.get("recommended_feed", {}) if engine_mode == "OWLREADY2_PELLET_REASONER" else {}
        feed_to_rule = {
            "Pelet_Micro_Apung": "Rule_14A_Feed_Micro_Floating",
            "Pelet_Sedang_Apung": "Rule_14B_Feed_Medium_Floating",
            "Pakan_Predator_Tinggi_Protein": "Rule_14D_Feed_Predator_HighProtein",
            "Wafer_Tenggelam_Herbivora": "Rule_14E_Feed_Herbivore_Bottom_Wafer",
            "Pelet_Tenggelam_Omnivora": "Rule_14F_Feed_Omnivore_Bottom_Sinking",
            "Pelet_Herbivora_Apung": "Rule_14G_Feed_Herbivore_Floating",
        }

        for sp in resolved:
            sp_id = sp["Species_Individual"]
            diet = sp["dietType"]
            zone = sp["swimmingZone"]
            size_cm = float(sp["maxSize_cm"])
            zones_present.add(zone)

            if engine_mode == "OWLREADY2_PELLET_REASONER" and pellet_feed_map.get(sp_id) and fish_growth_stage != "bibit":
                feed_id = pellet_feed_map[sp_id][0]
                rule_id = feed_to_rule.get(feed_id, "Rule_14_Pellet_SWRL_Feed")
                inf_type = "PELLET_SROIQD_SWRL"
            else:
                if diet == "carnivore" and size_cm > 12.0:
                    feed_id = "Pakan_Predator_Tinggi_Protein"
                    rule_id = "Rule_14D_Feed_Predator_HighProtein"
                elif diet == "herbivore" and zone == "bottom":
                    feed_id = "Wafer_Tenggelam_Herbivora"
                    rule_id = "Rule_14E_Feed_Herbivore_Bottom_Wafer"
                elif diet == "herbivore" and zone in ("middle", "top"):
                    feed_id = "Pelet_Herbivora_Apung"
                    rule_id = "Rule_14G_Feed_Herbivore_Floating"
                elif zone == "bottom":
                    feed_id = "Pelet_Tenggelam_Omnivora"
                    rule_id = "Rule_14F_Feed_Omnivore_Bottom_Sinking"
                elif size_cm <= 6.0 or fish_growth_stage == "bibit":
                    feed_id = "Pelet_Micro_Apung"
                    rule_id = "Rule_14A_Feed_Micro_Floating"
                else:
                    feed_id = "Pelet_Sedang_Apung"
                    rule_id = "Rule_14B_Feed_Medium_Floating"
                inf_type = "FORWARD_CHAINING"

            feed_obj = self.feed_types[feed_id]

            extra_tip = None
            if care_goal == "pertumbuhan":
                extra_tip = "Tips Percepat Pertumbuhan: Selingi 2–3 kali seminggu dengan pakan tinggi protein (cacing sutra atau artemia untuk ikan kecil; udang kupas atau cacing beku untuk ikan sedang–besar)."
            elif care_goal == "warna":
                extra_tip = "Tips Cerahkan Warna: Pilih varian pakan yang diperkaya Spirulina, Astaxanthin, atau udang rebon kering."

            recommendations.append({
                "category": f"{diet_id_map.get(diet, diet)} • Zona {zone_id_map.get(zone, zone)}",
                "species_id": sp_id,
                "title": f"{sp['Common_Name_ID']} — {feed_obj['label']}",
                "detail": f"Jadwal Pemberian: {feed_obj['feeding_schedule']}",
                "extra_tip": extra_tip,
            })

            traces.append(RuleTraceItem(
                rule_id=rule_id,
                inference_type=inf_type,
                task_domain="Task 3: Rekomendasi Pakan",
                premises_matched=[
                    f"hasDietType = '{diet}'",
                    f"hasSwimmingZone = '{zone}'",
                    f"hasMaxSizeCm = {self._format_number(size_cm)} cm, Fase = '{fish_growth_stage}'",
                ],
                inferred_conclusion=f"recommendedFeed({sp_id}, {feed_id})",
                actionable_directive=f"Berikan {feed_obj['label']}.",
            ))

        if "bottom" in zones_present and ("top" in zones_present or "middle" in zones_present):
            warnings.append(format_warning(
                code="Multi_Zone_Feeding_Tip",
                severity="LOW",
                title="Teknik Pemberian Pakan Multi-Lapisan",
                message="Tebarkan pelet apung terlebih dahulu agar ikan permukaan dan tengah sibuk makan, baru jatuhkan pelet atau wafer tenggelam untuk ikan dasar agar kebagian makanan.",
            ))

        warnings.append(format_warning(
            code="Anti_Overfeeding_Rule",
            severity="LOW",
            title="Hindari Pakan Berlebih (Overfeeding)",
            message="Berikan pakan secukupnya hingga habis dalam waktu 2 menit. Sisa pakan yang menumpuk di dasar adalah penyebab utama air cepat keruh dan berbau.",
        ))

        return {
            "engine_mode": engine_mode,
            "overall_status": "IDEAL",
            "summary": f"Panduan jenis pakan, ukuran butiran, dan jadwal makan berhasil dipetakan untuk {len(resolved)} spesies.",
            "display_metrics": [
                {"label": "Spesies Dipetakan", "value": f"{len(resolved)} Jenis", "tone": "neutral"},
                {"label": "Zona Makan Aktif", "value": ", ".join(zone_id_map[z] for z in sorted(zones_present)), "tone": "good"},
                {"label": "Fokus Perawatan", "value": care_goal.capitalize(), "subtext": f"Fase {fish_growth_stage}", "tone": "neutral"},
            ],
            "computed_metrics": {
                "species_evaluated": len(resolved),
                "zones_covered": sorted(list(zones_present)),
                "growth_stage": fish_growth_stage,
                "care_goal": care_goal,
            },
            "warnings": warnings,
            "recommendations": recommendations,
            "reasoning_trace": traces,
        }
