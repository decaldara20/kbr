import os
import math
from pathlib import Path
from typing import Dict, Tuple
import pandas as pd

# ==============================================================================
# EXTRACT_FISHBASE_V3.PY
# Sinkronisasi Data Morfometri (FishBase & SeaLifeBase Parquet Snapshot) +
# Perhitungan Dimensi Footprint Ekologis (Standar Seriously Fish) untuk ABox v3
# ==============================================================================

# Snapshot publik resmi rOpenSci / FishBase & SeaLifeBase Parquet di Hugging Face
FISHBASE_SPECIES_PARQUET_URL = (
    "https://huggingface.co/datasets/cboettig/fishbase/resolve/main/data/fb/v24.07/parquet/species.parquet"
)
SEALIFEBASE_SPECIES_PARQUET_URL = (
    "https://huggingface.co/datasets/cboettig/fishbase/resolve/main/data/slb/v24.07/parquet/species.parquet"
)

INPUT_CSV = "abox_species_curated_v2.csv"
OUTPUT_CSV = "abox_species_curated_v3.csv"


def try_fetch_parquet_lengths() -> Dict[str, Tuple[float, str]]:
    """
    Mencoba menarik data Length (Max TL/SL cm) & CommonLength langsung dari
    snapshot Parquet FishBase & SeaLifeBase (butuh internet + pyarrow/fastparquet).
    Jika lingkungan offline atau pyarrow belum terinstal, fallback aman ke data kurasi v2.
    """
    lookup: Dict[str, Tuple[float, str]] = {}
    for source_name, url in [
        ("FishBase_Parquet", FISHBASE_SPECIES_PARQUET_URL),
        ("SeaLifeBase_Parquet", SEALIFEBASE_SPECIES_PARQUET_URL),
    ]:
        try:
            print(f"[INFO] Membaca snapshot {source_name} dari Hugging Face...")
            df_fb = pd.read_parquet(url, columns=["Genus", "Species", "Length", "CommonLength"])
            df_fb = df_fb.dropna(subset=["Genus", "Species"])
            for _, r in df_fb.iterrows():
                sci = f"{str(r['Genus']).strip()}_{str(r['Species']).strip()}".lower()
                # Prioritaskan CommonLength jika realistis untuk akuarium, atau Length (max TL)
                val = r["Length"] if pd.notna(r["Length"]) and float(r["Length"]) > 0 else r["CommonLength"]
                if pd.notna(val) and float(val) > 0:
                    lookup[sci] = (round(float(val), 1), source_name)
            print(f"[OK] Berhasil memuat {len(lookup)} entri dari {source_name}.")
        except Exception as e:
            print(f"[WARN] Lewati fetch online {source_name} ({type(e).__name__}: {e}). Menggunakan baseline lokal.")
    return lookup


def compute_stage_metrics(row: pd.Series) -> Dict[str, float]:
    """
    Menghitung ukuran tubuh dan kebutuhan akuarium bertingkat (Baby, Remaja, Dewasa)
    serta dimensi footprint minimal (Panjang x Lebar cm) mengikuti kaidah ekologis
    Seriously Fish & tabel praktik akuaris (termasuk kurva Channa).
    """
    adult_cm = float(row["maxSize_cm"])
    adult_tank_l = float(row["minTankSize_L"])
    family = str(row["Family_Class"])
    genus = str(row["Genus_Class"])
    is_invert = bool(row["copperSensitivity"])

    # Pengali panjang renang ekologis berdasarkan perilaku renang famili
    # Ikan perenang aktif/schooling butuh panjang tangki 6x-8x panjang tubuh;
    # Ikan ambush/soliter (Channa, Betta, Pleco) cukup 4x-5x panjang tubuh.
    active_swimmer_families = {"Cyprinidae", "Characidae", "Pangasiidae", "Serrasalmidae"}
    ambush_families = {"Channidae", "Osphronemidae", "Loricariidae", "Mastacembelidae", "Synbranchidae"}

    if is_invert or adult_cm <= 8.0:
        # Biota nano & udang/keong: perbedaan fase kecil tidak mengubah kebutuhan tangki secara drastis
        baby_cm = round(max(1.5, adult_cm * 0.45), 1)
        juv_cm = round(max(2.0, adult_cm * 0.72), 1)

        min_tank_baby = round(max(15.0, adult_tank_l * 0.75))
        min_tank_juv = round(max(15.0, adult_tank_l * 0.9))
        if adult_tank_l <= 30.0:
            min_tank_baby = adult_tank_l
            min_tank_juv = adult_tank_l

        min_len_adult = round(max(30.0, adult_cm * (7.5 if family in active_swimmer_families else 5.0)))
        min_wid_adult = round(max(20.0, min_len_adult * 0.5))
        min_len_juv = round(max(25.0, min_len_adult * 0.85))
        min_wid_juv = round(max(20.0, min_wid_adult * 0.9))
        min_len_baby = round(max(25.0, min_len_adult * 0.75))
        min_wid_baby = round(max(20.0, min_wid_adult * 0.85))
    elif genus == "Channa":
        # Kalibrasi persis dengan tabel Channa komunitas akuaris:
        # Baby 5-10cm -> 20L (40x25cm), Remaja 10-20cm -> 45-60L (60x30cm),
        # Dewasa Sedang 25-40cm -> 120L+ (80x40cm), Monster >50cm -> 300-500L+ (150x50cm)
        if adult_cm >= 50.0:
            baby_cm, juv_cm = 8.0, 18.0
            min_tank_baby, min_tank_juv = 20.0, 50.0
            min_len_baby, min_wid_baby = 40.0, 25.0
            min_len_juv, min_wid_juv = 60.0, 30.0
            min_len_adult = round(max(120.0, min(200.0, adult_cm * 2.2)))
            min_wid_adult = round(max(50.0, min(80.0, adult_cm * 0.85)))
        elif adult_cm >= 24.0:
            baby_cm, juv_cm = 7.0, 15.0
            min_tank_baby, min_tank_juv = 20.0, 45.0
            min_len_baby, min_wid_baby = 40.0, 25.0
            min_len_juv, min_wid_juv = 60.0, 30.0
            min_len_adult = round(max(80.0, adult_cm * 3.0))
            min_wid_adult = round(max(40.0, adult_cm * 1.25))
        else:
            # Dwarf Channa (bleheri, andrao, gachua, orientalis: 13-20 cm)
            baby_cm, juv_cm = 6.0, 11.0
            min_tank_baby, min_tank_juv = 20.0, 40.0
            min_len_baby, min_wid_baby = 40.0, 25.0
            min_len_juv, min_wid_juv = 50.0, 30.0
            min_len_adult = round(max(60.0, adult_cm * 3.8))
            min_wid_adult = round(max(30.0, adult_cm * 1.6))
    else:
        # Ikan sedang hingga monster umum (> 8 cm)
        baby_cm = round(max(4.0, min(12.0, adult_cm * 0.25)), 1)
        juv_cm = round(max(baby_cm + 2.0, min(30.0, adult_cm * 0.55)), 1)

        len_mult = 5.5 if family in active_swimmer_families else (3.5 if family in ambush_families else 4.5)
        wid_mult = 1.5 if adult_cm <= 25.0 else 1.15

        min_len_baby = round(max(35.0, baby_cm * len_mult))
        min_wid_baby = round(max(20.0, baby_cm * wid_mult))
        min_tank_baby = round(max(20.0, min(adult_tank_l * 0.35, (min_len_baby * min_wid_baby * 25.0) / 1000.0)))

        min_len_juv = round(max(50.0, juv_cm * (len_mult * 0.9)))
        min_wid_juv = round(max(28.0, juv_cm * wid_mult))
        min_tank_juv = round(max(min_tank_baby + 10.0, min(adult_tank_l * 0.65, (min_len_juv * min_wid_juv * 30.0) / 1000.0)))

        min_len_adult = round(max(min_len_juv + 10.0, min(250.0, adult_cm * (len_mult * 0.75 if adult_cm > 40 else len_mult * 0.9))))
        min_wid_adult = round(max(min_wid_juv + 5.0, min(100.0, adult_cm * wid_mult)))

    # Bulatkan dimensi ke kelipatan 5 cm agar natural untuk akuaris Indonesia
    def round5(val: float) -> float:
        return float(int(round(val / 5.0) * 5))

    return {
        "size_baby_cm": baby_cm,
        "size_juvenile_cm": juv_cm,
        "minTank_baby_L": round5(min_tank_baby),
        "minTank_juvenile_L": round5(min_tank_juv),
        "minLength_baby_cm": round5(min_len_baby),
        "minWidth_baby_cm": round5(min_wid_baby),
        "minLength_juvenile_cm": round5(min_len_juv),
        "minWidth_juvenile_cm": round5(min_wid_juv),
        "minLength_adult_cm": round5(min_len_adult),
        "minWidth_adult_cm": round5(min_wid_adult),
    }


def main():
    input_path = Path(INPUT_CSV)
    if not input_path.exists():
        # Cek jika dijalankan dari folder backend_kbr
        alt = Path("data") / INPUT_CSV
        if alt.exists():
            input_path = alt
        else:
            raise FileNotFoundError(f"Tidak menemukan {INPUT_CSV}")

    df = pd.read_csv(input_path)
    parquet_lookup = try_fetch_parquet_lengths()

    matched_fb = 0
    sources = []
    stage_rows = []

    for idx, row in df.iterrows():
        key = str(row["Species_Individual"]).strip().lower()
        src = "Curated_FishBase_SeriouslyFish_Baseline"
        if key in parquet_lookup:
            fb_len, fb_src = parquet_lookup[key]
            # Gunakan panjang FishBase jika valid & tidak ekstrem di luar konteks akuarium domestik
            if 1.5 <= fb_len <= 250.0:
                df.at[idx, "maxSize_cm"] = fb_len
                row = df.loc[idx]
                src = fb_src
                matched_fb += 1
        sources.append(src)
        stage_rows.append(compute_stage_metrics(row))

    df_stages = pd.DataFrame(stage_rows)
    df_out = pd.concat([df, df_stages], axis=1)
    df_out["morphometrySource"] = sources

    # Validasi ketertiban hierarki fase: baby <= juvenile <= adult
    assert (df_out["size_baby_cm"] <= df_out["size_juvenile_cm"]).all()
    assert (df_out["size_juvenile_cm"] <= df_out["maxSize_cm"]).all()
    assert (df_out["minTank_baby_L"] <= df_out["minTank_juvenile_L"]).all()
    assert (df_out["minTank_juvenile_L"] <= df_out["minTankSize_L"]).all()

    df_out.to_csv(OUTPUT_CSV, index=False)
    print(f"[SUKSES] {OUTPUT_CSV} berhasil dibuat ({len(df_out)} spesies, {len(df_out.columns)} kolom).")
    print(f"         Sinkronisasi Parquet online: {matched_fb}/{len(df_out)} spesies.")
    return df_out


if __name__ == "__main__":
    main()
