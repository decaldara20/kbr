import type { KBRCatalog, TaskRouteMeta } from "./types";

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_KBR_API_URL || "http://127.0.0.1:8000";

export const TASK_ROUTES: TaskRouteMeta[] = [
  {
    id: "TASK_1",
    badge: "Modul 01",
    href: "/eco_ideal",
    endpoint: "/api/kbr/task-1",
    shortTitle: "Ekosistem Ideal",
    title: "Rekomendasi Penyusunan Ekosistem Akuarium Ideal",
    shortDesc:
      "Bangun ekosistem akuarium yang aman sesuai fase pertumbuhan biota.",
    fullDesc:
      "Evaluasi kecocokan spesies, estimasi volume tangki, filtrasi, dekorasi hardscape, sumber air, suhu ruangan, hingga pencahayaan untuk fase Baby, Remaja, dan Dewasa.",
  },
  {
    id: "TASK_2",
    badge: "Modul 02",
    href: "/aklimatisasi",
    endpoint: "/api/kbr/task-2",
    shortTitle: "Aklimatisasi",
    title: "Rekomendasi & Tata Cara Aklimatisasi Biota",
    shortDesc:
      "Panduan adaptasi biota baru berdasarkan kepekaan osmotik & durasi perjalanan.",
    fullDesc:
      "Susun prosedur aklimatisasi yang aman untuk ikan maupun invertebrata yang baru dibeli agar terhindar dari syok suhu dan perubahan parameter air.",
  },
  {
    id: "TASK_3",
    badge: "Modul 03",
    href: "/pakan_nutrisi",
    endpoint: "/api/kbr/task-3",
    shortTitle: "Pakan & Nutrisi",
    title: "Rekomendasi Pakan untuk Kesehatan & Pertumbuhan",
    shortDesc:
      "Tentukan pola pakan ideal sesuai jenis diet, ukuran, dan target perawatan.",
    fullDesc:
      "Rekomendasi komposisi pakan berdasarkan zona renang, tipe diet (karnivora, omnivora, herbivora), fase ukuran ikan, dan fokus perawatan harian, pertumbuhan, atau warna.",
  },
  {
    id: "TASK_4",
    badge: "Modul 04",
    href: "/diagnosa_kendala",
    endpoint: "/api/kbr/task-4",
    shortTitle: "Diagnosa Kendala",
    title: "Diagnosa Kendala Akuarium & Langkah Mitigasi",
    shortDesc:
      "Telusuri akar penyebab ikan stres, mogok makan, atau kualitas air memburuk.",
    fullDesc:
      "Analisis berbasis Backward Chaining untuk menelusuri penyebab keluhan perilaku ikan dari kondisi air, suhu ruangan, keberadaan heater, hingga interaksi antarpenghuni.",
  },
  {
    id: "TASK_5",
    badge: "Modul 05",
    href: "/alur_pengobatan",
    endpoint: "/api/kbr/task-5",
    shortTitle: "Alur Pengobatan",
    title: "Alur Pengobatan Luka Fisik atau Indikasi Penyakit",
    shortDesc:
      "Identifikasi luka atau penyakit dengan proteksi otomatis bagi udang & keong.",
    fullDesc:
      "Panduan penanganan luka fisik mekanis maupun indikasi penyakit visual disertai penyaringan otomatis obat berbahaya (seperti tembaga/copper) bagi invertebrata.",
  },
];

// Shared Botanical Freshwater Design System Input Classes (Light & Dark Ready)
export const INPUT_CLASS =
  "w-full bg-input text-foreground placeholder:text-input-placeholder font-medium text-sm px-3.5 py-2.5 rounded-xl border border-border hover:border-sage focus:outline-none focus:border-accent focus:ring-3 focus:ring-accent/20 transition-all duration-200";

export const SELECT_CLASS =
  "w-full bg-input text-foreground font-medium text-sm px-3.5 py-2.5 rounded-xl border border-border hover:border-sage focus:outline-none focus:border-accent focus:ring-3 focus:ring-accent/20 transition-all duration-200 cursor-pointer";

export const LABEL_CLASS =
  "block text-xs font-semibold tracking-wide text-muted mb-1.5";

// ==============================================================================
// FALLBACK CATALOG (PREVIEW MODE SAAT SERVER BELUM AKTIF)
// ==============================================================================
export const FALLBACK_CATALOG: KBRCatalog = {
  species: [
    {
      species_id: "Channa_marulioides",
      common_name_id: "Channa Maru (Emperor Snakehead)",
      order: "Perciformes",
      family: "Channidae",
      diet_type: "carnivore",
      temperament: "aggressive",
      swimming_zone: "middle",
      osmotic_sensitivity: "low",
      size_baby_cm: 8,
      size_juvenile_cm: 18,
      max_size_cm: 65,
      min_tank_baby_l: 20,
      min_tank_juvenile_l: 50,
      min_tank_size_l: 400,
      copper_sensitive: false,
      bioload_score: 5,
      schooling_min: 1,
    },
    {
      species_id: "Paracheirodon_innesi",
      common_name_id: "Neon Tetra",
      order: "Characiformes",
      family: "Characidae",
      diet_type: "omnivore",
      temperament: "peaceful",
      swimming_zone: "middle",
      osmotic_sensitivity: "medium",
      size_baby_cm: 1.8,
      size_juvenile_cm: 2.9,
      max_size_cm: 4,
      min_tank_baby_l: 30,
      min_tank_juvenile_l: 35,
      min_tank_size_l: 40,
      copper_sensitive: false,
      bioload_score: 1,
      schooling_min: 6,
    },
    {
      species_id: "Poecilia_reticulata",
      common_name_id: "Ikan Guppy",
      order: "Cyprinodontiformes",
      family: "Poeciliidae",
      diet_type: "omnivore",
      temperament: "peaceful",
      swimming_zone: "top",
      osmotic_sensitivity: "low",
      size_baby_cm: 2.2,
      size_juvenile_cm: 3.6,
      max_size_cm: 5,
      min_tank_baby_l: 30,
      min_tank_juvenile_l: 30,
      min_tank_size_l: 30,
      copper_sensitive: false,
      bioload_score: 1,
      schooling_min: 3,
    },
    {
      species_id: "Symphysodon_discus",
      common_name_id: "Ikan Discus",
      order: "Perciformes",
      family: "Cichlidae",
      diet_type: "omnivore",
      temperament: "peaceful",
      swimming_zone: "middle",
      osmotic_sensitivity: "high",
      size_baby_cm: 5,
      size_juvenile_cm: 11,
      max_size_cm: 20,
      min_tank_baby_l: 20,
      min_tank_juvenile_l: 40,
      min_tank_size_l: 200,
      copper_sensitive: false,
      bioload_score: 3,
      schooling_min: 4,
    },
    {
      species_id: "Corydoras_panda",
      common_name_id: "Panda Corydoras",
      order: "Siluriformes",
      family: "Callichthyidae",
      diet_type: "omnivore",
      temperament: "peaceful",
      swimming_zone: "bottom",
      osmotic_sensitivity: "medium",
      size_baby_cm: 2.2,
      size_juvenile_cm: 3.6,
      max_size_cm: 5,
      min_tank_baby_l: 30,
      min_tank_juvenile_l: 35,
      min_tank_size_l: 40,
      copper_sensitive: false,
      bioload_score: 1,
      schooling_min: 5,
    },
    {
      species_id: "Neocaridina_davidi",
      common_name_id: "Udang Red Cherry (RCS)",
      order: "Decapoda",
      family: "Atyidae",
      diet_type: "omnivore",
      temperament: "peaceful",
      swimming_zone: "bottom",
      osmotic_sensitivity: "high",
      size_baby_cm: 1.5,
      size_juvenile_cm: 2.2,
      max_size_cm: 3,
      min_tank_baby_l: 15,
      min_tank_juvenile_l: 15,
      min_tank_size_l: 15,
      copper_sensitive: true,
      bioload_score: 1,
      schooling_min: 5,
    },
  ],
  filters: [
    {
      id: "Tanpa_Filter_Wadah_Polos",
      label: "Tanpa Filter (Wadah Soliter / Toples)",
      filtration_power: 1,
    },
    {
      id: "Filter_Sponge_Sederhana",
      label: "Filter Sponge / Bio-Foam",
      filtration_power: 3,
    },
    {
      id: "Filter_Internal_Powerhead",
      label: "Filter Internal Celup",
      filtration_power: 6,
    },
    {
      id: "Filter_Hang_On_Back_HOB",
      label: "Filter Gantung (HOB)",
      filtration_power: 8,
    },
    {
      id: "Filter_Top_Box_Standar",
      label: "Filter Talang / Top Filter",
      filtration_power: 12,
    },
    {
      id: "Filter_Canister_Eksternal",
      label: "Filter Canister Eksternal",
      filtration_power: 20,
    },
    {
      id: "Filter_Sump_Bottom",
      label: "Filter Sump Bawah",
      filtration_power: 30,
    },
  ],
  hardscapes: [
    {
      id: "Batu_Kapur_Seiryu",
      label: "Batu Seiryu / Batu Kapur (Menaikkan pH)",
      ph_shift: "alkaline",
    },
    {
      id: "Karang_Jahe_Crushed_Coral",
      label: "Karang Jahe (Menaikkan pH & KH)",
      ph_shift: "alkaline",
    },
    {
      id: "Daun_Ketapang_Kering",
      label: "Daun Ketapang (Menurunkan pH / Tanin)",
      ph_shift: "acidic",
    },
    {
      id: "Kayu_Rasamala_Driftwood",
      label: "Kayu Rasamala / Bakau (Menurunkan pH)",
      ph_shift: "acidic",
    },
    {
      id: "Aquasoil_Aktif_Humic",
      label: "Substrat Aquasoil Aktif (Buffer pH Asam)",
      ph_shift: "acidic",
    },
    {
      id: "Batu_Lava_Rock_Merah",
      label: "Batu Lava Rock (Netral / Porous)",
      ph_shift: "neutral",
    },
    {
      id: "Pasir_Silika_Putih",
      label: "Pasir Silika Netral",
      ph_shift: "neutral",
    },
  ],
  lighting: [
    { id: "Lampu_LED_Low_10W", label: "Lampu LED Low Light" },
    { id: "Lampu_LED_Medium_24W", label: "Lampu LED Medium Light" },
    { id: "Lampu_WRGB_High_50W", label: "Lampu WRGB High Light" },
  ],
  co2_systems: [
    { id: "Setup_Tanpa_CO2", label: "Tanpa Injeksi CO2 (Low-Tech)" },
    { id: "Setup_CO2_DIY_Ragul", label: "Sistem CO2 DIY" },
    { id: "Setup_CO2_Tabung_Silinder", label: "Sistem CO2 Tabung Pressurized" },
  ],
  water_sources: [
    {
      id: "Air_PDAM_Langsung",
      label: "Air PDAM / PAM Langsung dari Keran (Belum Diendapkan)",
    },
    {
      id: "Air_PDAM_Endapan",
      label: "Air PDAM yang Sudah Diendapkan >= 24 Jam / Diberi Anti-Klorin",
    },
    { id: "Air_Sumur_Bor", label: "Air Sumur / Air Tanah Jernih" },
    {
      id: "Air_Galon_RO",
      label: "Air Galon Isi Ulang / Air RO / Air Hujan Bersih",
    },
  ],
  room_conditions: [
    {
      id: "Ruang_Ber_AC",
      label: "Ruangan Ber-AC Rutin (Suhu Sejuk/Dingin 19-23°C)",
    },
    {
      id: "Ruang_Biasa_Sejuk",
      label: "Ruangan Biasa / Teduh Dalam Rumah (25-28°C)",
    },
    {
      id: "Ruang_Panas_Matahari",
      label: "Ruangan Panas / Terkena Sinar Matahari Langsung (>29°C)",
    },
  ],
  water_observations: [
    {
      id: "Tangki_Baru_Kurang_14_Hari",
      label: "Akuarium baru diisi air kurang dari 2 minggu (belum cycling)",
    },
    {
      id: "Air_Berkabut_Putih",
      label: "Air tampak berkabut putih susu (cloudy water)",
    },
    {
      id: "Air_Bau_Amis_Busuk",
      label: "Air tercium bau amis menyengat atau bau busuk",
    },
    {
      id: "Air_Hijau_Berlumut",
      label: "Air berubah hijau pekat atau kaca/batu cepat ditumbuhi lumut",
    },
    {
      id: "Sisa_Pakan_Menumpuk",
      label: "Banyak sisa pakan atau kotoran menumpuk di dasar akuarium",
    },
  ],
  task4_complaints: [
    {
      symptom_id: "Gejala_Tidak_Nafsu_Makan",
      label: "Ikan tidak nafsu makan / mogok makan / memuntahkan pakan",
    },
    {
      symptom_id: "Gejala_Lesu_Bersembunyi_Pojok",
      label: "Ikan lesu, diam di dasar, atau terus bersembunyi di pojok",
    },
    {
      symptom_id: "Gejala_Gesek_Badan_Ke_Dekorasi",
      label: "Ikan sering menggesekkan badan ke batu, kayu, atau kaca (flashing)",
    },
    {
      symptom_id: "Gejala_Insang_Merah_Megap",
      label: "Ikan megap-megap di permukaan air atau insang tampak kemerahan",
    },
  ],
  task5_visual_symptoms: [
    {
      symptom_id: "Gejala_Luka_Lecet_Sisik_Lepas",
      symptom_label:
        "Luka lecet, goresan merah, atau sisik terlepas (tanpa bintik putih atau kapas)",
      condition_name:
        "Luka Fisik Mekanis / Sirip Robek Akibat Benturan atau Perkelahian",
      is_physical_injury: true,
    },
    {
      symptom_id: "Gejala_Bintik_Putih_Garam",
      symptom_label: "Bintik putih halus seperti taburan garam di kulit dan sirip",
      condition_name: "Penyakit Ich / White Spot",
      is_physical_injury: false,
    },
    {
      symptom_id: "Gejala_Sirip_Robek_Membusuk",
      symptom_label:
        "Ujung sirip geripis, membusuk, atau tampak garis putih kusam",
      condition_name: "Busuk Sirip / Fin Rot",
      is_physical_injury: false,
    },
    {
      symptom_id: "Gejala_Kapas_Putih_Tubuh",
      symptom_label:
        "Tumbuh serabut putih lembut menyerupai kapas di kulit, mulut, atau luka",
      condition_name: "Infeksi Jamur Kapas (Saprolegniasis)",
      is_physical_injury: false,
    },
    {
      symptom_id: "Gejala_Sisik_Nanas_Perut_Bengkak",
      symptom_label:
        "Sisik mengembang seperti buah nanas disertai perut membengkak",
      condition_name: "Dropsy / Sisik Nanas",
      is_physical_injury: false,
    },
    {
      symptom_id: "Gejala_Insang_Merah_Megap",
      symptom_label:
        "Ikan megap-megap di permukaan air dengan insang tampak kemerahan",
      condition_name: "Keracunan Amonia / Nitrit",
      is_physical_injury: false,
    },
    {
      symptom_id: "Gejala_Tubuh_Berlendir_Garis_Merah",
      symptom_label:
        "Tubuh tampak berlendir pekat, berdebu keemasan, atau bergurat merah",
      condition_name: "Penyakit Velvet / Karat Emas",
      is_physical_injury: false,
    },
  ],
};