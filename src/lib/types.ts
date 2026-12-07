// ==============================================================================
// TYPES & API CONTRACT v3 (DUAL-HORIZON + HUMAN LAYER + ACADEMIC TRACE)
// ==============================================================================

export type GrowthStage = "baby" | "remaja" | "dewasa";
export type TaskTabId = "TASK_1" | "TASK_2" | "TASK_3" | "TASK_4" | "TASK_5";
export type Task3GrowthStage = "bibit" | "dewasa";
export type Task3CareGoal = "harian" | "pertumbuhan" | "warna";
export type TriStateString = "false" | "true" | "unknown";

export interface SpeciesItem {
  species_id: string;
  common_name_id: string;
  order: string;
  family: string;
  diet_type: string;
  temperament: string;
  swimming_zone: string;
  osmotic_sensitivity: string;
  size_baby_cm: number;
  size_juvenile_cm: number;
  max_size_cm: number;
  min_tank_baby_l: number;
  min_tank_juvenile_l: number;
  min_tank_size_l: number;
  min_length_baby_cm?: number;
  min_length_juvenile_cm?: number;
  min_length_adult_cm?: number;
  copper_sensitive: boolean;
  bioload_score: number;
  schooling_min: number;
}

export interface FilterOption {
  id: string;
  label: string;
  filtration_power: number;
}

export interface HardscapeOption {
  id: string;
  label: string;
  ph_shift: string;
}

export interface SimpleOption {
  id: string;
  label: string;
}

export interface ComplaintOption {
  symptom_id: string;
  label: string;
}

export interface VisualSymptomOption {
  symptom_id: string;
  symptom_label: string;
  condition_name: string;
  is_physical_injury: boolean;
}

export interface KBRCatalog {
  species: SpeciesItem[];
  filters: FilterOption[];
  hardscapes: HardscapeOption[];
  lighting: SimpleOption[];
  co2_systems: SimpleOption[];
  water_sources: SimpleOption[];
  room_conditions: SimpleOption[];
  water_observations: SimpleOption[];
  task4_complaints: ComplaintOption[];
  task5_visual_symptoms: VisualSymptomOption[];
}

export interface DisplayMetricItem {
  label: string;
  value: string;
  subtext?: string | null;
  tone: "neutral" | "good" | "warning" | "danger";
}

export interface WarningItem {
  code: string;
  severity: "HIGH" | "MEDIUM" | "LOW";
  badge_label: string;
  title: string;
  message: string;
}

export interface RuleTraceItem {
  rule_id: string;
  inference_type: string;
  task_domain: string;
  premises_matched: string[];
  inferred_conclusion: string;
  actionable_directive: string;
}

export interface BlockedMedicationItem {
  medication_id: string;
  medication_name: string;
  reason: string;
}

export interface FollowUpQuestionItem {
  question_id: string;
  question: string;
  maps_to_observations?: string[];
  maps_to_field?: string;
}

export interface KBRConsultResponse {
  task_id: string;
  task_name: string;
  engine_mode: string;
  overall_status: string;
  status_label: string;
  summary: string;
  display_metrics: DisplayMetricItem[];
  computed_metrics: Record<string, unknown>;
  warnings: WarningItem[];
  recommendations: Array<Record<string, unknown>>;
  blocked_items: BlockedMedicationItem[];
  follow_up_questions: FollowUpQuestionItem[];
  reasoning_trace: RuleTraceItem[];
}

// --- PAYLOAD INTERFACES PER TASK (SESUAI BACKEND FASTAPI) ---

export interface Task1InhabitantInput {
  species_id: string;
  count: number;
  growth_stage: GrowthStage;
}

export interface Task1Payload {
  inhabitants: Task1InhabitantInput[];
  panjang_cm: number;
  lebar_cm: number;
  tinggi_cm: number;
  filter_id: string;
  hardscape_ids: string[];
  water_source_id: string;
  room_condition_id: string;
  lighting_id: string;
  co2_id: string;
  light_hours_per_day: number;
  has_live_plants_or_shelter: boolean;
}

export interface Task2Payload {
  species_ids: string[];
  long_travel_time: boolean;
  room_condition_id: string;
}

export interface Task3Payload {
  species_ids: string[];
  fish_growth_stage: Task3GrowthStage;
  care_goal: Task3CareGoal;
}

export interface Task4Payload {
  primary_complaint_id: string;
  target_species_id: string | null;
  water_source_id: string | null;
  room_condition_id: string | null;
  has_heater: boolean | null;
  water_observations: string[];
  is_chased_by_other_fish: boolean | null;
}

export interface Task5Payload {
  sick_species_id: string;
  visual_symptom_ids: string[];
  tankmate_species_ids: string[];
  has_invertebrates_manual_flag: boolean;
}

export interface TaskRouteMeta {
  id: TaskTabId;
  badge: string;
  href: string;
  endpoint: string;
  shortTitle: string;
  title: string;
  shortDesc: string;
  fullDesc: string;
}