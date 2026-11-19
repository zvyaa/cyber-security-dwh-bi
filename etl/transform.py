"""
transform.py  —  TAHAP TRANSFORM (Bronze -> Silver)
Mengubah data mentah hasil Extract menjadi data bersih yang siap dimuat ke skema stg.
Kode aturan (TC-, TV-, TS-, TE-, TB-) mengikuti Tabel 15 laporan UTS.

Output di data/clean/:
  stg_kev.csv                  1 baris = 1 CVE
  stg_lifecycle.csv            1 baris = 1 produk x cycle (SEMUA cycle; cycle terpilih ditandai)
  stg_product_match.csv        1 baris = 1 pasangan vendor+produk KEV -> slug endoflife
  stg_attack_tactic.csv        1 baris = 1 taktik
  stg_attack_technique.csv     1 baris = 1 teknik x taktik  (637 teknik -> 830 baris, TS-04)
  stg_attack_software.csv      1 baris = 1 software
  stg_attack_group.csv         1 baris = 1 threat group
  stg_attack_relationship.csv  hanya relasi "uses" (TB-05)
  stg_mapping.csv              1 baris = 1 CVE x teknik x mapping_type (CTID)
  validation_issues.csv        semua baris yang melanggar aturan (TC-04: tidak dihapus diam-diam)
  transform_summary.csv        jumlah baris sebelum/sesudah tiap tabel (TV-08)

Cara menjalankan:  python etl/transform.py
"""
import re

import pandas as pd

from config import (ALIAS_FILE, ATTACK_VERSION, CLEAN_DIR, CTID_MAPPING_SOURCE,
                    PERIOD_END, PERIOD_START)
from extract import extract_all
from logger import get_logger

log = get_logger("transform")

CUTOFF = pd.Timestamp(PERIOD_END)
START = pd.Timestamp(PERIOD_START)
CVE_PATTERN = r"^CVE-\d{4}-\d{4,}$"

issues = []        # penampung catatan validasi
summary = []       # penampung jumlah baris (TV-08)


# =============================================================================
# Fungsi bantu
# =============================================================================
def add_issue(rule, source, key, message):
    issues.append({"rule_code": rule, "source": source, "record_key": key, "message": message})


def clean_text(s: pd.Series) -> pd.Series:
    """TC-01: NBSP/U+202F -> spasi biasa, rapikan spasi tepi & spasi berulang."""
    return (s.astype("string")
             .str.replace(" ", " ", regex=False)
             .str.replace(" ", " ", regex=False)
             .str.replace(r"\s+", " ", regex=True)
             .str.strip())


def norm_key(s) -> str:
    """Kunci pencocokan: huruf kecil, hanya huruf & angka. 'PAN-OS' -> 'panos'."""
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def parse_flag_date(value):
    """Kolom endoflife (eol, support, extendedSupport) bisa berisi TANGGAL, True, atau False.
    Dipisah jadi (tanggal, flag) supaya tidak tertukar."""
    if pd.isna(value):
        return pd.NaT, None
    text = str(value).strip()
    if text.lower() == "true":
        return pd.NaT, True
    if text.lower() == "false":
        return pd.NaT, False
    date = pd.to_datetime(text, errors="coerce")
    return date, (None if pd.isna(date) else True)


def record(table, rows_in, df_out):
    summary.append({"table": table, "rows_in": rows_in, "rows_out": len(df_out)})
    log.info(f"{table:<28} {rows_in:>6,} -> {len(df_out):>6,} baris")


# =============================================================================
# 1. KEV
# =============================================================================
def transform_kev(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    n_in = len(df)

    # TC-01 rapikan teks
    text_cols = ["cveID", "vendorProject", "product", "vulnerabilityName", "shortDescription",
                 "requiredAction", "knownRansomwareCampaignUse", "forensicTriage", "notes"]
    for c in text_cols:
        df[c] = clean_text(df[c])

    # notes: buang segmen kosong "; ;" (sesuai log pembersihan manual)
    df["notes"] = df["notes"].apply(
        lambda x: "; ".join(p.strip() for p in str(x).split(";") if p.strip()) if pd.notna(x) else x)

    # TC-01 seragamkan huruf besar/kecil nama produk PER VENDOR
    # (Apple 'iOS' dan Cisco 'IOS' tidak digabung karena vendornya beda)
    df["_pkey"] = df["vendorProject"].str.lower() + "|" + df["product"].str.lower()
    canonical = (df.groupby(["_pkey", "product"]).size().reset_index(name="n")
                   .sort_values(["_pkey", "n", "product"], ascending=[True, False, True])
                   .drop_duplicates("_pkey").set_index("_pkey")["product"])
    before = df["product"].copy()
    df["product"] = df["_pkey"].map(canonical)
    changed = (before != df["product"]).sum()
    if changed:
        log.info(f"KEV: {changed} nama produk diseragamkan huruf besar/kecilnya")

    # TS-02 tanggal
    df["dateAdded"] = pd.to_datetime(df["dateAdded"], errors="coerce")
    df["dueDate"] = pd.to_datetime(df["dueDate"], errors="coerce")

    # TV-01 pola CVE
    bad = ~df["cveID"].fillna("").str.match(CVE_PATTERN)
    for cve in df.loc[bad, "cveID"]:
        add_issue("TV-01", "kev", cve, "Format cveID tidak valid -> baris tidak dimuat")
    df = df[~bad]

    # TC-02 duplikat berdasarkan kunci bisnis cveID
    dup = df["cveID"].duplicated(keep="first")
    for cve in df.loc[dup, "cveID"]:
        add_issue("TC-02", "kev", cve, "cveID ganda -> baris kedua tidak dimuat")
    df = df[~dup]

    # TV-02 dateAdded dalam periode
    out = df["dateAdded"].isna() | (df["dateAdded"] < START) | (df["dateAdded"] > CUTOFF)
    for cve in df.loc[out, "cveID"]:
        add_issue("TV-02", "kev", cve, "dateAdded di luar periode analisis -> tidak dimuat")
    df = df[~out]

    # TV-03 dueDate tidak lebih awal dari dateAdded (dicatat, baris tetap dimuat)
    for cve in df.loc[df["dueDate"] < df["dateAdded"], "cveID"]:
        add_issue("TV-03", "kev", cve, "dueDate lebih awal dari dateAdded (baris tetap dimuat)")

    # TS-06 nama kolom ke skema target; kolom cwes tidak dipakai (di luar ruang lingkup)
    stg = pd.DataFrame({
        "cve_id": df["cveID"].str.upper(),                       # TS-01
        "vendor_name": df["vendorProject"],
        "product_name": df["product"],
        "vulnerability_name": df["vulnerabilityName"],
        "date_added": df["dateAdded"].dt.date,
        "due_date": df["dueDate"].dt.date,
        "remediation_days": (df["dueDate"] - df["dateAdded"]).dt.days,
        "ransomware_use": df["knownRansomwareCampaignUse"],
        "forensic_triage": df["forensicTriage"],
        "short_description": df["shortDescription"],
        "required_action": df["requiredAction"],
        "notes": df["notes"],
        "source_system": "CISA KEV",
    })
    record("stg_kev", n_in, stg)
    return stg


# =============================================================================
# 2. endoflife.date (lifecycle)
# =============================================================================
def lifecycle_status(eol_date, eol_flag):
    """TS-05 + TB-03: tiga label, dinilai pada cutoff 8 Okt 2026.
    eol=False artinya vendor BELUM menandai EOL -> bukan berarti pasti masih didukung."""
    if pd.notna(eol_date):
        return "Sudah EOL" if eol_date <= CUTOFF else "Belum EOL"
    if eol_flag is True:
        return "Sudah EOL"
    return "Tidak ditandai EOL"


def transform_lifecycle(raw: pd.DataFrame, katalog: pd.DataFrame, slug_log: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    n_in = len(df)

    # Audit hasil pemanggilan API per slug
    for _, r in slug_log[slug_log["status"].astype(str).str.upper() != "BERHASIL"].iterrows():
        add_issue("TV-04", "endoflife", r["slug"], f"API gagal (HTTP {r['http_status']})")

    df["slug"] = clean_text(df["slug"]).str.lower()            # TS-01
    df["cycle"] = clean_text(df["cycle"].astype(str))

    # TC-02 duplikat slug + cycle
    dup = df.duplicated(["slug", "cycle"], keep="first")
    for _, r in df[dup].iterrows():
        add_issue("TC-02", "endoflife", f"{r['slug']}|{r['cycle']}", "slug+cycle ganda -> tidak dimuat")
    df = df[~dup]

    # TS-02 / TV-04 tanggal
    df["release_date"] = pd.to_datetime(df["releaseDate"], errors="coerce")
    for _, r in df[df["release_date"].isna()].iterrows():
        add_issue("TV-04", "endoflife", f"{r['slug']}|{r['cycle']}", "releaseDate tidak valid (dibiarkan NULL)")

    eol = df["eol"].apply(parse_flag_date)
    df["eol_date"] = [d for d, _ in eol]                         # TC-03: kosong tetap NULL
    df["eol_flag"] = [f for _, f in eol]
    sup = df["support"].apply(parse_flag_date)
    df["support_end_date"] = [d for d, _ in sup]
    ext = df["extendedSupport"].apply(parse_flag_date)
    df["extended_support_date"] = [d for d, _ in ext]

    df["lifecycle_status"] = [lifecycle_status(d, f) for d, f in zip(df["eol_date"], df["eol_flag"])]

    # Pemilihan SATU cycle per produk (Pilihan A):
    # cycle terbaru yang SUDAH dirilis per cutoff (releaseDate <= 8 Okt 2026).
    # Seri: ambil nama cycle terbesar (contoh Windows 11-26h2-w > 11-26h2-e).
    eligible = df[df["release_date"].notna() & (df["release_date"] <= CUTOFF)]
    chosen = (eligible.sort_values(["slug", "release_date", "cycle"])
                      .groupby("slug").tail(1).index)
    df["is_selected_cycle"] = df.index.isin(chosen)

    # Gabungkan atribut produk dari katalog (kolom A-J saja)
    kat = katalog.rename(columns={"Slug": "slug", "Nama Produk": "product_name",
                                  "Kategori": "category", "Tag": "tags"})
    kat["slug"] = clean_text(kat["slug"]).str.lower()
    df = df.merge(kat[["slug", "product_name", "category", "tags"]], on="slug", how="left")

    stg = pd.DataFrame({
        "eol_slug": df["slug"],
        "product_name": df["product_name"].fillna(df["nama_produk_katalog"]),
        "category": df["category"],
        "cycle": df["cycle"],
        "release_date": df["release_date"].dt.date,
        "support_end_date": pd.to_datetime(df["support_end_date"]).dt.date,
        "eol_date": pd.to_datetime(df["eol_date"]).dt.date,
        "extended_support_date": pd.to_datetime(df["extended_support_date"]).dt.date,
        "lifecycle_status": df["lifecycle_status"],
        "is_lts": df["lts"].astype(str).str.lower().map({"true": "Ya"}).fillna("Tidak"),   # TS-03
        "latest_version": clean_text(df["latest"].astype(str)),
        "latest_release_date": pd.to_datetime(df["latestReleaseDate"], errors="coerce").dt.date,
        "is_selected_cycle": df["is_selected_cycle"],
        "snapshot_utc": df["snapshot_utc"],                      # TE-04
        "source_system": "endoflife.date",
    })
    record("stg_lifecycle", n_in, stg)
    log.info(f"  cycle terpilih: {stg['is_selected_cycle'].sum()} produk | status: "
             f"{stg[stg['is_selected_cycle']]['lifecycle_status'].value_counts().to_dict()}")
    return stg


# =============================================================================
# 3. Pencocokan produk KEV -> slug endoflife (TE-03)
#    Urutan: alias terkurasi (Data Steward) -> exact match -> UNMATCHED
# =============================================================================
def match_products(stg_kev: pd.DataFrame, katalog: pd.DataFrame) -> pd.DataFrame:
    # Indeks kunci endoflife: slug, nama produk, nama alternatif
    index = {}
    for _, r in katalog.iterrows():
        keys = {norm_key(r["Slug"]), norm_key(r["Nama Produk"])}
        if pd.notna(r["Nama Alternatif"]):
            keys |= {norm_key(a) for a in str(r["Nama Alternatif"]).split(",")}
        for k in keys:
            if k:
                index.setdefault(k, set()).add(str(r["Slug"]).strip().lower())

    alias = pd.read_csv(ALIAS_FILE, dtype=str).fillna("")
    alias["_k"] = alias["vendor_project"].map(norm_key) + "|" + alias["product"].map(norm_key)
    alias = alias.set_index("_k")

    pairs = (stg_kev.groupby(["vendor_name", "product_name"]).size()
                    .reset_index(name="cve_count"))
    out = []
    for _, r in pairs.iterrows():
        v, p = r["vendor_name"], r["product_name"]
        k = norm_key(v) + "|" + norm_key(p)

        if k in alias.index:                                     # 1) alias terkurasi
            a = alias.loc[k]
            status = "UNMATCHED" if a["match_status"] == "REJECTED" else a["match_status"]
            slug = a["eol_slug"] if status == "MATCHED" else None
            cand = a["eol_slug"] or None
            method, note = "ALIAS", a["reason"]
        else:                                                    # 2) exact match
            hits = index.get(norm_key(p), set()) | index.get(norm_key(v) + norm_key(p), set())
            if len(hits) == 1:
                status, slug, cand, method, note = "MATCHED", next(iter(hits)), next(iter(hits)), "EXACT", None
            elif len(hits) > 1:
                status, slug, cand, method, note = "AMBIGUOUS", None, ",".join(sorted(hits)), "EXACT", "Lebih dari satu kandidat"
            else:
                status, slug, cand, method, note = "UNMATCHED", None, None, "NONE", None

        if status != "MATCHED":
            add_issue("TE-03", "kev", f"{v}|{p}", f"Produk {status} ({r['cve_count']} CVE)")
        out.append({"vendor_name": v, "product_name": p, "eol_slug": slug,
                    "candidate_slug": cand, "match_method": method,
                    "eol_match_status": status, "match_note": note,
                    "cve_count": r["cve_count"]})

    stg = pd.DataFrame(out)
    record("stg_product_match", len(pairs), stg)
    by = stg.groupby("eol_match_status")["cve_count"].sum()
    total = by.sum()
    log.info("  CVE per status: " + ", ".join(f"{k}={v} ({v/total:.1%})" for k, v in by.items()))
    return stg


# =============================================================================
# 4. MITRE ATT&CK v15.1
# =============================================================================
def transform_attack(attack: dict):
    tac = attack["tactics"]
    stg_tactic = pd.DataFrame({
        "tactic_id": clean_text(tac["ID"]).str.upper(),
        "tactic_name": clean_text(tac["name"]),
        "source_version": ATTACK_VERSION,
    })
    record("stg_attack_tactic", len(tac), stg_tactic)
    tactic_lookup = dict(zip(stg_tactic["tactic_name"].str.lower(), stg_tactic["tactic_id"]))

    # TS-04: satu baris per pasangan teknik-taktik
    t = attack["techniques"].copy()
    t["tactic_name"] = t["tactics"].astype(str).str.split(",")
    t = t.explode("tactic_name")
    t["tactic_name"] = clean_text(t["tactic_name"])
    stg_tech = pd.DataFrame({
        "technique_id": clean_text(t["ID"]).str.upper(),
        "technique_name": clean_text(t["name"]),
        "tactic_name": t["tactic_name"],
        "tactic_id": t["tactic_name"].str.lower().map(tactic_lookup),
        "is_sub_technique": t["is sub-technique"].astype(bool),
        "parent_technique_id": clean_text(t["sub-technique of"]),
        "platforms": clean_text(t["platforms"]),
        "url": t["url"],
        "source_version": ATTACK_VERSION,                        # TE-04
    })
    for _, r in stg_tech[stg_tech["tactic_id"].isna()].iterrows():
        add_issue("TV-05", "attack", r["technique_id"], f"Taktik '{r['tactic_name']}' tidak dikenal")
    record("stg_attack_technique", len(attack["techniques"]), stg_tech)

    s = attack["software"]
    stg_sw = pd.DataFrame({
        "software_id": clean_text(s["ID"]).str.upper(),
        "software_name": clean_text(s["name"]),
        "software_type": clean_text(s["type"]),
        "platforms": clean_text(s["platforms"]),
        "url": s["url"],
        "source_version": ATTACK_VERSION,
    }).drop_duplicates("software_id")
    record("stg_attack_software", len(s), stg_sw)

    g = attack["groups"]
    stg_grp = pd.DataFrame({
        "group_id": clean_text(g["ID"]).str.upper(),
        "group_name": clean_text(g["name"]),
        "associated_groups": clean_text(g["associated groups"]) if "associated groups" in g else None,
        "url": g["url"],
        "source_version": ATTACK_VERSION,
    }).drop_duplicates("group_id")
    record("stg_attack_group", len(g), stg_grp)

    # TB-05: hanya relasi "uses" antara group/software dan technique/software
    r = attack["relationships"]
    rel = r[(r["mapping type"] == "uses")
            & r["source type"].isin(["group", "software"])
            & r["target type"].isin(["technique", "software"])].copy()
    stg_rel = pd.DataFrame({
        "source_id": clean_text(rel["source ID"]).str.upper(),
        "source_type": rel["source type"],
        "relationship_type": rel["mapping type"],
        "target_id": clean_text(rel["target ID"]).str.upper(),
        "target_type": rel["target type"],
        "source_version": ATTACK_VERSION,
    }).drop_duplicates()

    # TV-05: semua ID harus ada di baseline v15.1
    valid = (set(stg_tech["technique_id"]) | set(stg_sw["software_id"]) | set(stg_grp["group_id"]))
    bad = ~stg_rel["source_id"].isin(valid) | ~stg_rel["target_id"].isin(valid)
    for _, x in stg_rel[bad].iterrows():
        add_issue("TV-05", "attack", f"{x['source_id']}->{x['target_id']}", "ID tidak ada di baseline v15.1")
    stg_rel = stg_rel[~bad]
    record("stg_attack_relationship", len(r), stg_rel)

    return stg_tactic, stg_tech, stg_sw, stg_grp, stg_rel


# =============================================================================
# 5. Mapping CVE -> ATT&CK (CTID)
# =============================================================================
def transform_mapping(raw: pd.DataFrame, stg_kev: pd.DataFrame, stg_tech: pd.DataFrame) -> pd.DataFrame:
    m = raw.copy()
    stg = pd.DataFrame({
        "cve_id": clean_text(m["capability_id"]).str.upper(),
        "technique_id": clean_text(m["attack_object_id"]).str.upper(),
        "technique_name": clean_text(m["attack_object_name"]),
        "mapping_type": clean_text(m["mapping_type"]),
        "capability_group": clean_text(m["capability_group"]),
        "attack_version": m["attack_version"].astype(str),
        "mapping_source": CTID_MAPPING_SOURCE,                   # TB-04
    })
    keep = pd.Series(True, index=stg.index)

    bad_cve = ~stg["cve_id"].isin(stg_kev["cve_id"])            # TV-06
    for _, r in stg[bad_cve].iterrows():
        add_issue("TV-06", "ctid", f"{r['cve_id']}|{r['technique_id']}", "CVE tidak ada di KEV -> tidak dimuat")
    bad_tech = ~stg["technique_id"].isin(stg_tech["technique_id"])   # TV-05
    for _, r in stg[bad_tech].iterrows():
        add_issue("TV-05", "ctid", f"{r['cve_id']}|{r['technique_id']}", "Teknik tidak ada di ATT&CK v15.1 -> tidak dimuat")
    keep &= ~bad_cve & ~bad_tech

    dup = stg.duplicated(["cve_id", "technique_id", "mapping_type"])   # TC-02
    for _, r in stg[dup].iterrows():
        add_issue("TC-02", "ctid", f"{r['cve_id']}|{r['technique_id']}", "Mapping ganda -> tidak dimuat")
    keep &= ~dup

    out = stg[keep]
    record("stg_mapping", len(raw), out)
    return out


# =============================================================================
# Jalankan semua & simpan ke data/clean
# =============================================================================
def transform_all(data: dict) -> dict:
    issues.clear()
    summary.clear()
    log.info("=" * 60)
    log.info("TRANSFORM dimulai")

    kev = transform_kev(data["kev"]["KEV_Data"])
    eol = data["endoflife"]
    lifecycle = transform_lifecycle(eol["Lifecycle_Rilis_API"], eol["Katalog_Produk"], eol["Log_Setiap_Slug"])
    product_match = match_products(kev, eol["Katalog_Produk"])
    tactic, tech, sw, grp, rel = transform_attack(data["attack"])
    mapping = transform_mapping(data["ctid"]["Sheet1"], kev, tech)

    tables = {
        "stg_kev": kev, "stg_lifecycle": lifecycle, "stg_product_match": product_match,
        "stg_attack_tactic": tactic, "stg_attack_technique": tech,
        "stg_attack_software": sw, "stg_attack_group": grp,
        "stg_attack_relationship": rel, "stg_mapping": mapping,
    }

    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    for name, df in tables.items():
        df.to_csv(CLEAN_DIR / f"{name}.csv", index=False, encoding="utf-8")
    issues_df = pd.DataFrame(issues, columns=["rule_code", "source", "record_key", "message"])
    issues_df.to_csv(CLEAN_DIR / "validation_issues.csv", index=False, encoding="utf-8")
    pd.DataFrame(summary).to_csv(CLEAN_DIR / "transform_summary.csv", index=False, encoding="utf-8")

    log.info(f"Catatan validasi: {len(issues_df)} baris -> data/clean/validation_issues.csv")
    if len(issues_df):
        log.info("  per aturan: " + str(issues_df["rule_code"].value_counts().to_dict()))
    log.info(f"TRANSFORM selesai: {len(tables)} tabel ditulis ke data/clean/")
    tables["validation_issues"] = issues_df
    return tables


if __name__ == "__main__":
    raw, _ = extract_all()
    transform_all(raw)
