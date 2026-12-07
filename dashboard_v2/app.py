import io

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import db
import style as S

st.set_page_config(page_title="Garda Aksara Siber | Cyber Risk Dashboard", page_icon=":material/shield:", layout="wide", initial_sidebar_state="auto")
S.inject_css()

try:
    y_min, y_max, vendor_list = db.filter_options()
except Exception as err:
    st.markdown(
        S.callout("err", "Dashboard belum bisa terhubung ke Data Warehouse", "Penyebab yang paling sering: Docker Desktop belum berjalan atau container cyber_dwh_db belum berstatus healthy. Langkah selanjutnya: buka Docker Desktop, tunggu container siap, lalu tekan Coba lagi."),
        unsafe_allow_html=True,
    )
    with st.expander("Detail teknis error"):
        st.code(str(err)[:600])
    st.button("Coba lagi")
    st.stop()

PAGES = ["Ringkasan", "Celah Keamanan", "Produk & EOL", "Teknik Serangan", "Kualitas Data", "Panduan"]
MAT = ["dashboard", "shield", "inventory_2", "track_changes", "fact_check", "menu_book"]
SUBS = [
    "Seberapa besar celah keamanan yang sudah dieksploitasi penyerang, dan ke mana prioritas perbaikan diarahkan?",
    "Vendor dan produk mana yang paling sering bermasalah, dan celah mana yang harus dikerjakan lebih dulu?",
    "Produk mana yang sudah tidak didukung vendor (EOL), dan berapa banyak celah yang menempel padanya?",
    "Teknik dan taktik serangan apa yang paling sering digunakan penyerang untuk memanfaatkan celah-celah ini?",
    "Apakah angka di dashboard sesuai dengan sumber dan Data Warehouse?",
    "Arti setiap angka, istilah, warna, sumber data, dan cara memakai dashboard ini.",
]
QUESTIONS = [
    ("Seberapa besar celah yang sudah dieksploitasi,", "dan mana yang harus diperbaiki dulu?"),
    ("Vendor dan produk mana yang paling sering bermasalah,", "dan celah mana yang dikerjakan lebih dulu?"),
    ("Produk mana yang sudah tidak didukung vendor (EOL),", "dan berapa celah yang menempel padanya?"),
    ("Teknik dan taktik apa yang paling sering digunakan penyerang", "untuk memanfaatkan celah ini?"),
    ("Apakah angka di dashboard", "sesuai dengan sumber dan Data Warehouse?"),
    ("Arti setiap angka, istilah, dan warna,", "serta cara memakai dashboard ini"),
]
ABOUT = (
    "Dashboard ini merangkum <b>celah keamanan (CVE) yang terbukti dieksploitasi penyerang</b> menurut daftar KEV dari CISA, "
    "lalu menghubungkannya dengan status dukungan produk (EOL) dan teknik serangan MITRE ATT&CK. "
    "Halaman ini menjelaskan cara memakainya, arti istilah dan warna, serta asal setiap angka."
)
RL = {"Semua": "Semua", "Known": "Ya (Known)", "Unknown": "Belum diketahui"}
T_ALL = "Semua celah"
T_RAN = "Digunakan ransomware"
RENAME = {"Masuk KEV": "Tanggal masuk KEV", "Ransomware": "Digunakan ransomware", "Batas remediasi (hari)": "Batas perbaikan (hari)"}
CFG = {"displayModeBar": False}
MAX_VENDOR = 5
RECENT = [7, 30, 90]
# Satu sumber definisi: dipakai oleh tooltip (?), Kamus istilah di sidebar, dan Glosarium.
G = {
    "CVE": "Nomor identitas publik untuk satu celah keamanan, misalnya CVE-2021-44228",
    "KEV": "Known Exploited Vulnerabilities, daftar dari CISA berisi celah yang terbukti sudah dieksploitasi penyerang",
    "CISA": "Badan keamanan siber Amerika Serikat yang mengelola daftar KEV",
    "Eksploitasi": "Penyerang benar-benar memanfaatkan celah untuk menyerang sistem",
    "Vendor": "Perusahaan atau proyek pembuat produk, misalnya Microsoft atau Apache",
    "Produk": "Perangkat lunak atau perangkat keras yang memiliki celah",
    "Ransomware": "Serangan yang mengunci data korban lalu meminta tebusan",
    "Perbaikan / patch": "Pembaruan dari vendor untuk menutup celah",
    "Batas waktu perbaikan": "Jumlah hari dari tanggal celah masuk KEV sampai jatuh tempo perbaikan dari CISA",
    "Median": "Nilai tengah setelah data diurutkan, sehingga tidak terpengaruh angka yang sangat besar atau sangat kecil",
    "EOL (End of Life)": "Produk yang sudah tidak didukung vendor, sehingga celahnya tidak akan ditambal lagi",
    "Siklus rilis": "Versi atau seri produk, misalnya Log4j 2.12; status EOL berlaku per siklus",
    "MITRE ATT&CK": "Basis pengetahuan MITRE tentang taktik dan teknik yang digunakan penyerang",
    "Taktik": "Tujuan penyerang pada satu tahap serangan, misalnya masuk awal atau menaikkan hak akses",
    "Teknik": "Cara spesifik penyerang mencapai taktik, misalnya mengeksploitasi aplikasi publik",
    "Kelompok penyerang": "Kelompok peretas yang tercatat MITRE memakai teknik tertentu",
}
GLOSS = [[k, v] for k, v in G.items()]
KAMUS = ["CVE", "KEV", "Ransomware", "EOL (End of Life)", "MITRE ATT&CK", "Batas waktu perbaikan", "Median"]
TIP = {
    "cve": f"CVE: {G['CVE']}.",
    "kev": f"KEV: {G['KEV']}.",
    "ransom": f"Celah yang tercatat digunakan dalam serangan ransomware. Ransomware: {G['Ransomware'].lower()}.",
    "due": f"Batas waktu perbaikan: {G['Batas waktu perbaikan'].lower()}. Ditampilkan sebagai median: {G['Median'].lower()}.",
    "eol": f"EOL: {G['EOL (End of Life)'].lower()}.",
    "attack": f"ATT&CK: {G['MITRE ATT&CK'].lower()}.",
    "vendor": f"Vendor: {G['Vendor'].lower()}.",
    "produk": f"Produk: {G['Produk'].lower()}.",
    "match": "Persentase celah yang berhasil dihubungkan ke data siklus hidup produk dari endoflife.date.",
    "teknik": f"Teknik: {G['Teknik'].lower()}.",
    "taktik": f"Taktik: {G['Taktik'].lower()}.",
    "grup": f"Kelompok penyerang: {G['Kelompok penyerang'].lower()}.",
}
# Langkah pemakaian: teks yang sama dipakai di Ringkasan dan Panduan.
HOWTO = [
    ("Pilih halaman", "Pakai menu di sidebar kiri. Setiap halaman menjawab satu pertanyaan."),
    ("Atur filter", "Tekan tombol periode atau Filter lain di bagian atas halaman. Semua halaman ikut berubah."),
    ("Klik grafik", "Grafik berpetunjuk Klik bisa diklik untuk melihat rincian. Klik lagi untuk membatalkan."),
    ("Pahami istilah", "Arahkan kursor ke tanda ? atau buka Kamus istilah di sidebar."),
    ("Kembali ke awal", "Tekan Hapus pilihan di bawah grafik, atau Reset filter di menu Filter lain."),
]
FAQ = [
    ("Di mana melihat daftar produk EOL?",
     "Di halaman <b>Produk & EOL</b>. Kartu paling atas menunjukkan jumlahnya, dan daftar lengkap bisa diunduh ke Excel."),
    ("Apakah \"Belum diketahui\" berarti aman?",
     "Tidak. Artinya belum ada catatan celah itu digunakan ransomware. Celahnya tetap sudah dieksploitasi dan tetap perlu diperbaiki."),
    ("Kenapa vendor hanya bisa dipilih maksimal 5?",
     "Filter vendor yang kosong berarti <b>semua vendor</b> ditampilkan. Batas 5 hanya berlaku saat membandingkan vendor, agar warnanya tetap mudah dibedakan."),
    ("Kenapa memakai median, bukan rata-rata?",
     "Beberapa celah punya batas waktu sangat panjang sehingga rata-rata ikut membengkak. Median lebih mewakili celah pada umumnya."),
    ("Muncul tulisan \"Memuat data\", apakah error?",
     "Bukan. Dashboard sedang mengambil data setelah filter diubah. Tombol <b>Muat ulang</b> di menu Filter lain mengambil data terbaru dari Data Warehouse."),
    ("Bagaimana memakai dashboard di ponsel?",
     "Menu halaman terbuka lewat tombol <b>&gt;&gt;</b> di kiri atas dan tertutup sendiri setelah halaman dipilih. Grafik yang padat tetap paling nyaman dilihat di laptop."),
]

for key, val in {"f_year": (y_min, y_max), "f_vendor": [], "f_ransom": "Semua", "nav": PAGES[0], "sel_ver": 0, "rec_days": 30}.items():
    if key not in st.session_state:
        st.session_state[key] = val


for key in ("f_year", "f_vendor", "f_ransom", "rec_days"):
    st.session_state[key] = st.session_state[key]


def go_page(p):
    st.session_state["nav"] = p
    st.session_state["to_top"] = True


def limit_vendor():
    v = st.session_state["f_vendor"]
    if len(v) > MAX_VENDOR:
        st.session_state["f_vendor"] = v[:MAX_VENDOR]
        st.session_state["vend_over"] = True


def reset_filters():
    st.session_state.update({"f_year": (y_min, y_max), "f_vendor": [], "f_ransom": "Semua"})
    st.session_state["sel_ver"] += 1


def refresh_data():
    st.cache_data.clear()


def clear_selection():
    st.session_state["sel_ver"] += 1


with st.sidebar:
    st.markdown(S.brand(), unsafe_allow_html=True)
    with st.container(key="nav"):
        for i, p in enumerate(PAGES):
            st.button(p, key=f"nav_{p}", icon=f":material/{MAT[i]}:", on_click=go_page, args=(p,), type="primary" if st.session_state["nav"] == p else "secondary", width="stretch")
    st.markdown('<div class="side-h">Bantuan</div>', unsafe_allow_html=True)
    st.markdown(S.kamus([(t, G[t]) for t in KAMUS], len(G)), unsafe_allow_html=True)

y1, y2 = st.session_state["f_year"]
vendors = tuple(st.session_state["f_vendor"])
ransom = st.session_state["f_ransom"] or "Semua"
F = (y1, y2, vendors, ransom)
ver = st.session_state["sel_ver"]
idx = PAGES.index(st.session_state["nav"])

last_t, last_run = db.last_load()
k = db.kpi(*F)
total = int(k["total_cve"])
all_total = int(db.kpi(y_min, y_max, (), "Semua")["total_cve"])


def fmt_ts(x):
    ts = pd.Timestamp(x)
    if ts.tzinfo is not None:
        ts = ts.tz_convert("Asia/Makassar")
    return ts.strftime("%d/%m/%Y %H:%M")


def pct(a, b):
    return (float(a) / float(b) * 100) if b else 0.0


def nz(x):
    return "-" if pd.isna(x) else x


def panel(name):
    return st.container(key=f"panel_{name}")


def sel(key, axis):
    try:
        pts = st.session_state[key]["selection"]["points"]
    except Exception:
        return []
    return list(dict.fromkeys(p[axis] for p in pts if p.get(axis) is not None))


def plot(fig, key, **kw):
    st.plotly_chart(fig, key=key, width="stretch", config=CFG, theme=None, **kw)


def show(fig, key, h, legend=True, click=False, flip=False):
    S.style_fig(fig, h, legend)
    if flip:
        fig.update_yaxes(showgrid=False)
        fig.update_xaxes(showgrid=True, gridcolor="#E6ECF4")
    plot(fig, key, **(dict(on_select="rerun", selection_mode="points") if click else {}))


def donut(names, vals, key, h, center, colors=None):
    tot = sum(vals) or 1
    labels = [f"{n} · {S.dec(v / tot * 100)}%" for n, v in zip(names, vals)]
    fig = go.Figure(go.Pie(labels=labels, values=vals, hole=0.64, sort=False, textinfo="none", marker=dict(colors=colors or S.SEQ, line=dict(color=S.PANEL, width=3))))
    fig.add_annotation(text=f"<b>{center}</b>", showarrow=False, font=dict(size=19, color=S.NAVY))
    n = len(names)
    S.style_fig(fig, h + 26 * n)
    fig.update_layout(margin=dict(l=8, r=8, t=16, b=26 * n + 16), legend=dict(orientation="v", x=0.5, xanchor="center", y=-0.02, yanchor="top", font=dict(size=13, color=S.TEXT)))
    plot(fig, key)


def gauge(value, label, key):
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=float(value),
            number=dict(suffix="%", valueformat=".1f", font=dict(size=32, color=S.NAVY)),
            title=dict(text=label, font=dict(size=14, color=S.TEXT)),
            gauge=dict(axis=dict(range=[0, 100], visible=False), bar=dict(color=S.BLUE, thickness=1), bgcolor="#E3E9F2", borderwidth=0),
        )
    )
    fig.update_layout(height=190, margin=dict(l=20, r=20, t=44, b=6), paper_bgcolor="rgba(0,0,0,0)", separators=",.", font=dict(family="Manrope, Inter, Segoe UI, sans-serif"))
    plot(fig, key)


def kpis(items):
    for col, it in zip(st.columns(len(items)), items):
        col.markdown(S.kpi(*it), unsafe_allow_html=True)
    st.write("")


def sel_bar(label, items):
    if items:
        a, b = st.columns([4, 1])
        a.markdown(S.chips([(label, ", ".join(map(str, items)))]), unsafe_allow_html=True)
        b.button("Hapus pilihan", on_click=clear_selection, key=f"clr_{label}", width="stretch", help="Bisa juga dengan klik dua kali di area kosong grafik")


def arr(v):
    # array numpy membuat validasi plotly jauh lebih cepat daripada pandas Series
    a = np.asarray(v)
    return a if a.dtype.kind in "biuf" else a.astype(object)


def hbar(x, y, color):
    # grafik batang horizontal; go.Bar jauh lebih ringan daripada plotly express
    fig = go.Figure(go.Bar(x=arr(x), y=arr(y), orientation="h", marker_color=color, hovertemplate="%{y}: %{x:,.0f} CVE<extra></extra>"))
    return labels(fig)


def grouped(df, x, col_a, col_b, horizontal=False):
    fig = go.Figure()
    kw = dict(orientation="h") if horizontal else {}
    xa, ya = (arr(df[col_a]), arr(df[x])) if horizontal else (arr(df[x]), arr(df[col_a]))
    xb, yb = (arr(df[col_b]), arr(df[x])) if horizontal else (arr(df[x]), arr(df[col_b]))
    fig.add_bar(x=xa, y=ya, name=T_ALL, marker_color=S.BLUE, **kw)
    fig.add_bar(x=xb, y=yb, name=T_RAN, marker_color=S.NAVY, **kw)
    fig.update_layout(barmode="group")
    return labels(fig, horizontal)


def labels(fig, horizontal=True, fmt=",.0f", suffix=""):
    v = "x" if horizontal else "y"
    fig.update_traces(texttemplate="%{" + v + ":" + fmt + "}" + suffix, textposition="outside", cliponaxis=False, textfont=dict(size=12, color=S.TEXT), selector=dict(type="bar"))
    return fig


def small_line(xs, ys, title_y, fmt=",.0f", suffix=""):
    fig = go.Figure(go.Scatter(x=arr(xs), y=arr(ys), mode="lines+markers+text", texttemplate="%{y:" + fmt + "}" + suffix, textposition="top center", textfont=dict(size=12, color=S.NAVY), cliponaxis=False,
                               line=dict(color=S.BLUE, width=3, shape="linear"), marker=dict(size=9, color=S.BLUE, line=dict(color="#FFFFFF", width=2))))
    fig.update_yaxes(title=title_y, rangemode="tozero")
    return fig


def search_box(key):
    return st.text_input("Cari", key=key, placeholder="Cari kode CVE, produk, atau nama celah, lalu tekan Enter", label_visibility="collapsed", icon=":material/search:").strip()


def found_note(q, n):
    if q:
        st.markdown(f'<div class="found">Hasil pencarian "{S.esc(q)}": {S.idn(n)} celah ditemukan.</div>', unsafe_allow_html=True)


@st.cache_data(show_spinner=False, max_entries=32)
def to_excel(df):
    # file Excel disimpan di cache: membuatnya ulang setiap klik memakan sekitar 1 detik
    buf = io.BytesIO()
    out = df.copy()
    for c in out.columns:
        if pd.api.types.is_datetime64_any_dtype(out[c]) and getattr(out[c].dt, "tz", None) is not None:
            out[c] = out[c].dt.tz_localize(None)
    out.to_excel(buf, index=False, engine="openpyxl")
    return buf.getvalue()


def download(df, name):
    st.download_button("Unduh Excel", to_excel(df), f"{name}.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", icon=":material/download:", key=f"dl_{name}")


BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def bln(x):
    ts = pd.to_datetime(str(x)[:7] + "-01")
    return f"{BULAN[ts.month - 1]} {ts.year}"


def filter_panel():
    st.multiselect("Vendor", vendor_list, key="f_vendor", placeholder="Semua vendor", on_change=limit_vendor, help=f"Kosong = semua vendor ditampilkan. Untuk membandingkan, pilih maksimal {MAX_VENDOR} vendor (ketik nama untuk mencari) agar warna grafik tetap mudah dibedakan.")
    nv = len(st.session_state["f_vendor"])
    vtxt = (f"Semua vendor ditampilkan. Pilih maks. {MAX_VENDOR} untuk membandingkan." if nv == 0
            else f"{nv} dari {MAX_VENDOR} vendor dipilih. Kosongkan untuk semua vendor.")
    st.markdown(f'<div class="vcount"><span class="vbar"><span style="width:{nv / MAX_VENDOR * 100:.0f}%"></span></span><span>{vtxt}</span></div>', unsafe_allow_html=True)
    if st.session_state.pop("vend_over", False):
        st.toast(f"Maksimal {MAX_VENDOR} vendor. Hapus salah satu vendor dulu untuk memilih yang lain.", icon=":material/info:")
    st.segmented_control("Digunakan ransomware?", list(RL), key="f_ransom", format_func=RL.get, help="Ya (Known) = tercatat digunakan dalam kampanye ransomware. Belum diketahui = belum ada catatan, bukan berarti aman.")
    a, b = st.columns(2)
    a.button("Reset filter", on_click=reset_filters, width="stretch", icon=":material/restart_alt:", help="Kembalikan semua filter ke awal")
    b.button("Muat ulang", on_click=refresh_data, width="stretch", icon=":material/refresh:", help="Ambil ulang data terbaru dari Data Warehouse")


def topbar():
    home = '<span class="home"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#1E73C8" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/></svg></span>'
    shown = f" · Menampilkan <b>{S.idn(total)}</b> dari {S.idn(all_total)} CVE" if idx <= 3 else ""
    left = (f'<div class="crumb">{home}<div><div class="crumb-t">Cyber Risk Dashboard<span class="sep">/</span><b>{S.esc(PAGES[idx])}</b></div>'
            f'<div class="crumb-s"><span class="dot"></span><span>Data diperbarui {S.esc(fmt_ts(last_t))} WITA{shown}</span></div></div></div>')
    with st.container(key="topbar"):
        if idx <= 3:
            a, b, c = st.columns([6, 2.2, 2.2], vertical_alignment="center")
            a.markdown(left, unsafe_allow_html=True)
            with b.popover(f"{y1}–{y2}" if y1 != y2 else f"{y1}", icon=":material/calendar_month:", width="stretch", help="Atur periode tahun masuk KEV"):
                st.slider("Periode (tahun masuk KEV)", y_min, y_max, key="f_year", help="Tahun saat celah dimasukkan ke daftar celah yang terbukti dieksploitasi (KEV).")
            n_on = (1 if vendors else 0) + (1 if ransom != "Semua" else 0)
            with c.popover(f"Filter lain · {n_on} aktif" if n_on else "Filter lain", icon=":material/tune:", width="stretch", help="Vendor dan status ransomware"):
                filter_panel()
        else:
            st.markdown(left, unsafe_allow_html=True)


def hero(q1, q2, answer, tags=(), label="", value="", badge="", kind="bad", foot=""):
    st.markdown(S.hero2(q1, q2, answer, tags, label, value, badge, kind, foot), unsafe_allow_html=True)


def warn_small():
    if total < 30:
        st.markdown(S.callout("warn", "Jumlah data sangat sedikit", f"Hanya {total} celah yang cocok dengan filter. Jumlah ini terlalu sedikit untuk menarik kesimpulan tentang tren, jadi baca grafik sebagai gambaran kasar saja. Perluas periode atau kurangi filter vendor agar hasilnya lebih bisa diandalkan."), unsafe_allow_html=True)


def page_overview():
    lc, at = db.lc_kpi(*F), db.at_kpi(*F)
    rn = int(k["ransom"])
    med = k["med_rem"]
    avg_txt = "-" if pd.isna(med) else f"{med:.0f} hari"
    yr = db.yearly(*F)
    yr["tahun"] = yr["tahun"].astype(int).astype(str)
    peak = yr.loc[yr["total"].idxmax()]
    tv7 = db.vendors_top(*F, n=7)
    top3 = ", ".join(S.esc(x) for x in tv7["vendor"].head(3))
    hero(
        *QUESTIONS[0],
        f"<b>{S.idn(total)} celah</b> terbukti digunakan penyerang pada {y1}–{y2}, terbanyak pada tahun {peak['tahun']}. "
        f"<b>{S.idn(rn)}</b> di antaranya digunakan ransomware, dan separuh celah harus diperbaiki dalam <b>{avg_txt}</b>. "
        f"Vendor paling terdampak: <b>{top3}</b>.",
        [(f"{S.idn(rn)} digunakan ransomware", "bad"), (f"{S.idn(lc['eol'])} di produk EOL", "bad"), (f"Median perbaikan {avg_txt}", "info")],
        "Celah dieksploitasi", S.idn(total), f"{S.dec(pct(rn, total))}% digunakan ransomware", "bad",
        "Sumber: daftar KEV (CISA), endoflife.date, dan MITRE ATT&CK. Tujuannya membantu menentukan celah mana yang diperbaiki lebih dulu.",
    )
    st.markdown(
        S.guide(HOWTO[1:4]),
        unsafe_allow_html=True,
    )
    warn_small()
    kpis(
        [
            ("Digunakan ransomware", S.idn(rn), f"{S.dec(pct(rn, total))}% dari total celah", "hot", TIP["ransom"]),
            ("Batas waktu perbaikan", avg_txt, "Median dari tanggal masuk KEV ke jatuh tempo", "", TIP["due"]),
            ("Celah pada produk EOL", S.idn(lc["eol"]), f"{S.dec(pct(lc['eol'], total))}% dari total celah", "hot", TIP["eol"]),
            ("Celah terpetakan ke ATT&CK", f"{S.dec(pct(at['cve'], total))}%", f"{S.idn(at['cve'])} CVE punya pemetaan teknik", "", TIP["attack"]),
        ]
    )
    years = [str(y) for y in sel(f"ov_year_{ver}", "x")]
    pick = tuple(str(v) for v in sel(f"ov_vend_{ver}", "x"))
    mo = db.monthly(*F)
    mo["bulan"] = mo["bulan"].astype(str).str.strip()
    mv = mo[mo["bulan"].str[:4].isin(years)] if years else mo

    left, right = st.columns([2, 1])
    with left:
        with panel("trend"):
            if len(mv):
                mp = mv.loc[mv["total"].idxmax()]
                ttl = f"Lonjakan terbesar: {bln(mp['bulan'])}, {S.idn(mp['total'])} celah dalam sebulan"
            else:
                ttl = "Celah baru per bulan"
            sub = ("Tahun dipilih: " + ", ".join(years) + " · " if years else "") + "Jumlah celah yang masuk daftar KEV setiap bulan"
            st.markdown(S.head(ttl, sub), unsafe_allow_html=True)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=arr(mv["bulan"]), y=arr(mv["total"]), name=T_ALL, mode="lines", line=dict(color=S.BLUE, width=3, shape="linear"), fill="tozeroy", fillcolor="rgba(30,115,200,0.18)"))
            fig.add_trace(go.Scatter(x=arr(mv["bulan"]), y=arr(mv["ransomware"]), name=T_RAN, mode="lines", line=dict(color=S.NAVY, width=2.5, shape="linear")))
            if len(mv):
                fig.add_trace(go.Scatter(x=[mp["bulan"]], y=[mp["total"]], mode="markers+text", text=[f"{int(mp['total'])} celah"], textposition="middle right", showlegend=False, marker=dict(size=13, color=S.BLUE, line=dict(color="#FFFFFF", width=3)), textfont=dict(size=13, color=S.NAVY)))
            show(fig, "ov_trend", 640)
            st.markdown('<div class="note">Lonjakan di awal periode terjadi karena daftar KEV baru dibuka dan langsung memuat banyak celah lama, jadi belum tentu berarti serangan melonjak.</div>', unsafe_allow_html=True)
    with right:
        with panel("share"):
            v1 = tv7.iloc[0]
            st.markdown(S.head(f"{S.esc(v1['vendor'])} menyumbang {S.dec(pct(v1['total'], total))}% celah", "Porsi 7 vendor teratas, sisanya digabung", pill="Top 7"), unsafe_allow_html=True)
            rest = total - int(tv7["total"].sum())
            names = tv7["vendor"].tolist() + (["Vendor lain"] if rest > 0 else [])
            vals = tv7["total"].tolist() + ([rest] if rest > 0 else [])
            donut(names, vals, "ov_share", 250, S.idn(total), S.VENDOR[: len(tv7)] + [S.SLATE])
            gauge(pct(rn, total), "Celah yang digunakan ransomware", "ov_gauge")

    c1, c2 = st.columns(2)
    with c1:
        with panel("yearly"):
            st.markdown(S.head(f"{peak['tahun']} jadi tahun tersibuk: {S.idn(peak['total'])} celah", "Klik batang tahun untuk memfokuskan tren di atas. Klik lagi untuk membatalkan.", pill="klik"), unsafe_allow_html=True)
            show(grouped(yr, "tahun", "total", "ransomware"), f"ov_year_{ver}", 360, click=True)
            sel_bar("Tahun dipilih", years)
    with c2:
        with panel("vend"):
            tv8 = db.vendors_top(*F, n=8)
            st.markdown(S.head(f"{S.esc(tv8.iloc[0]['vendor'])} paling sering bermasalah: {S.idn(tv8.iloc[0]['total'])} celah", "Klik batang vendor untuk menyaring tabel celah terbaru. Klik lagi untuk membatalkan.", pill="klik"), unsafe_allow_html=True)
            fig = grouped(tv8, "vendor", "total", "ransomware")
            fig.update_xaxes(tickangle=-25)
            show(fig, f"ov_vend_{ver}", 360, click=True)
            sel_bar("Vendor dipilih", pick)

    t, u = st.columns([2, 1])
    with t:
        with panel("recent"):
            hdr = st.empty()
            days = st.segmented_control("Kurun waktu", RECENT, key="rec_days", format_func=lambda d: f"{d} hari terakhir", label_visibility="collapsed") or 30
            q = search_box("q_ov")
            full = db.cve_list(*F, pick, q)
            if len(full):
                tgl = pd.to_datetime(full["Masuk KEV"])
                end = tgl.max().normalize()
                start = end - pd.Timedelta(days=days - 1)
                recent = full[tgl >= start]
                df = recent.head(10)
                sub = f"Celah yang masuk KEV pada {start:%d/%m/%Y} sampai {end:%d/%m/%Y} ({days} hari terakhir dari tanggal data terbaru): <b>{S.idn(len(recent))} celah</b>" + (", ditampilkan 10 terbaru." if len(recent) > 10 else ".")
            else:
                recent = df = full
                sub = "Mengikuti filter, pencarian, dan vendor yang diklik."
            hdr.markdown(S.head(f"Celah terbaru · {days} hari terakhir", sub, help_text="Terbaru dihitung dari tanggal masuk KEV paling akhir pada data yang sedang difilter, lalu mundur sesuai kurun waktu yang dipilih."), unsafe_allow_html=True)
            found_note(q, len(recent))
            if len(df):
                rows = [[f'<span class="nw">{S.esc(r["CVE"])}</span>', S.esc(nz(r["Vendor"])), S.esc(nz(r["Produk"])), f'<span class="nw">{pd.to_datetime(r["Masuk KEV"]):%d/%m/%Y}</span>', S.badge("Ya (Known)", "bad", "Tercatat digunakan dalam kampanye ransomware") if str(r["Ransomware"]).lower() == "known" else S.badge("Belum diketahui", "info", "Belum ada catatan digunakan ransomware, bukan berarti aman")] for _, r in df.iterrows()]
                st.markdown(S.table(["CVE", "Vendor", "Produk", "Tanggal masuk KEV", "Digunakan ransomware"], rows), unsafe_allow_html=True)
            else:
                st.markdown(S.callout("info", "Tidak ada celah yang cocok", "Hapus kata pencarian atau pilihan vendor pada grafik untuk melihat data lagi."), unsafe_allow_html=True)
    with u:
        with panel("ratio"):
            r = (yr["ransomware"] / yr["total"] * 100).round(1)
            arah = "turun" if r.iloc[-1] < r.iloc[0] else "naik"
            st.markdown(S.head(f"Porsi ransomware {arah} dari {S.dec(r.iloc[0], 0)}% ke {S.dec(r.iloc[-1], 0)}%", f"Persentase celah tiap tahun yang digunakan ransomware ({yr['tahun'].iloc[0]}–{yr['tahun'].iloc[-1]})"), unsafe_allow_html=True)
            show(small_line(yr["tahun"], r, "%", ".0f", "%"), "ov_ratio", 320, legend=False)
        with panel("recentvend"):
            rv = recent["Vendor"].fillna("-").value_counts().head(5).sort_values() if len(recent) else pd.Series(dtype=int)
            if len(rv):
                st.markdown(S.head(f"{S.esc(rv.index[-1])} paling banyak menambah celah baru", f"5 vendor teratas pada {days} hari terakhir"), unsafe_allow_html=True)
                fig = hbar(rv.values, rv.index, S.BLUE)
                fig.update_layout(xaxis_title="Jumlah CVE", yaxis_title=None)
                show(fig, "ov_recentvend", 120 + 42 * len(rv), legend=False, flip=True)
            else:
                st.markdown(S.head("Vendor pada celah terbaru"), unsafe_allow_html=True)
                st.markdown('<div class="note">Belum ada celah pada kurun waktu ini.</div>', unsafe_allow_html=True)

    with panel("insight"):
        st.markdown(S.head("Insight untuk keputusan"), unsafe_allow_html=True)
        st.markdown(
            S.insight(
                f"{S.idn(total)} celah dieksploitasi pada {y1}–{y2}, puncaknya tahun {peak['tahun']} ({S.idn(peak['total'])} celah). {S.dec(pct(rn, total))}% digunakan ransomware.",
                "Jumlah per tahun dipengaruhi cara CISA memasukkan celah ke daftar, termasuk pemuatan awal daftar, sehingga tren perlu dibaca hati-hati.",
                f"Beban kerja tim keamanan tidak merata antar tahun, dan celah yang digunakan ransomware berisiko bisnis lebih tinggi. Tiga vendor teratas: {top3}.",
                f"Dahulukan celah yang digunakan ransomware dan produk dari vendor teratas, dengan target perbaikan mengikuti median batas waktu {avg_txt}.",
            ),
            unsafe_allow_html=True,
        )


def page_vuln():
    rn = int(k["ransom"])
    rem = db.remediation(*F)
    tv = db.vendors_top(*F, n=15)
    pr = db.products_top(*F, n=12)
    med = float(rem["hari"].median()) if len(rem) else None
    med_txt = f"{S.dec(med, 0)} hari" if med is not None else "-"
    top1 = tv.iloc[0]
    share3 = pct(tv["total"].head(3).sum(), total)
    others = " dan ".join(S.esc(x) for x in tv["vendor"].iloc[1:3])
    hero(
        *QUESTIONS[1],
        f"<b>{S.esc(top1['vendor'])}</b> paling banyak dengan <b>{S.idn(top1['total'])} celah</b> ({S.dec(pct(top1['total'], total))}%)" + (f", disusul {others}" if others else "") + ". "
        f"Produk paling rentan: <b>{S.esc(pr.iloc[0]['produk']) if len(pr) else '-'}</b>. Separuh celah harus diperbaiki dalam <b>{med_txt}</b>, jadi dahulukan yang digunakan ransomware.",
        [(f"{S.idn(k['vendors'])} vendor terdampak", "info"), (f"{S.idn(k['products'])} produk terdampak", "info"), (f"{S.idn(rn)} digunakan ransomware", "bad")],
        "Porsi 3 vendor teratas", f"{S.dec(share3)}%", "Paparan menumpuk", "bad",
        "Klik batang vendor di grafik pertama untuk menyaring daftar CVE di bagian bawah.",
    )
    warn_small()
    kpis(
        [
            ("Celah terfilter", S.idn(total), "CVE unik", "", TIP["cve"]),
            ("Vendor terdampak", S.idn(k["vendors"]), "Vendor unik", "", TIP["vendor"]),
            ("Produk terdampak", S.idn(k["products"]), "Produk unik", "", TIP["produk"]),
            ("Digunakan ransomware", S.idn(rn), f"{S.dec(pct(rn, total))}% dari total celah", "hot", TIP["ransom"]),
        ]
    )
    pick = tuple(str(v) for v in sel(f"vu_vend_{ver}", "y"))
    left, right = st.columns([2, 1])
    with left:
        with panel("vend"):
            st.markdown(S.head(f"{S.esc(top1['vendor'])} memimpin dengan {S.idn(top1['total'])} celah", "15 vendor dengan celah terbanyak. Klik batang vendor untuk menyaring daftar CVE di bawah, klik lagi untuk membatalkan.", pill="klik"), unsafe_allow_html=True)
            show(grouped(tv.sort_values("total"), "vendor", "total", "ransomware", True), f"vu_vend_{ver}", 520, click=True, flip=True)
            sel_bar("Vendor dipilih", pick)
    with right:
        with panel("split"):
            st.markdown(S.head(f"{S.dec(pct(rn, total))}% celah digunakan ransomware", "Sisanya belum diketahui, bukan berarti aman", pill="Risiko"), unsafe_allow_html=True)
            donut(["Ya (Known)", "Belum diketahui"], [rn, total - rn], "vu_don", 250, S.idn(total), [S.NAVY, S.BLUE])
            gauge(share3, "Porsi 3 vendor teratas", "vu_gauge")

    a, b = st.columns(2)
    with a:
        with panel("prod"):
            p1 = pr.iloc[0] if len(pr) else None
            st.markdown(S.head(f"{S.esc(p1['produk'])} paling sering bermasalah" if p1 is not None else "Produk teratas", "12 produk dengan celah terbanyak (vendor - produk)"), unsafe_allow_html=True)
            pr_s = pr.sort_values("total")
            fig = hbar(pr_s["total"], pr_s["produk"], S.BLUE)
            fig.update_layout(xaxis_title="Jumlah CVE", yaxis_title=None)
            show(fig, "vu_prod", 520, legend=False, flip=True)
    with b:
        with panel("remed"):
            st.markdown(S.head(f"Separuh celah harus diperbaiki dalam {med_txt}", "Sebaran batas waktu perbaikan. Garis oranye = median (nilai tengah).", help_text=TIP["due"]), unsafe_allow_html=True)
            if med is not None:
                fig = go.Figure(go.Histogram(x=arr(rem["hari"]), nbinsx=25, marker_color=S.BLUE, hovertemplate="%{x} hari: %{y} CVE<extra></extra>"))
                fig.add_vline(x=med, line_color=S.ORANGE, line_dash="dash", line_width=3, annotation_text=f"median {S.dec(med, 0)} hari", annotation_position="top right", annotation_font=dict(color=S.ORANGE, size=13))
                fig.update_layout(xaxis_title="Hari", yaxis_title="Jumlah CVE", bargap=0.08)
                show(fig, "vu_hist", 520, legend=False)

    t, u = st.columns([2, 1])
    with t:
        with panel("cvelist"):
            st.markdown(S.head("Daftar celah (CVE)", "Diurutkan dari yang paling baru masuk KEV. Mengikuti filter, pencarian, dan vendor yang diklik."), unsafe_allow_html=True)
            q = search_box("q_vu")
            df = db.cve_list(*F, pick, q).rename(columns=RENAME)
            found_note(q, len(df))
            if len(df):
                st.dataframe(df, width="stretch", hide_index=True, height=380, column_config={"Tanggal masuk KEV": st.column_config.DateColumn(format="DD/MM/YYYY")})
                download(df, "daftar_celah")
            else:
                st.markdown(S.callout("info", "Tidak ada celah yang cocok", "Hapus kata pencarian atau pilihan vendor pada grafik."), unsafe_allow_html=True)
    with u:
        with panel("yline"):
            yr = db.yearly(*F)
            yr["tahun"] = yr["tahun"].astype(int).astype(str)
            yp = yr.loc[yr["total"].idxmax()]
            st.markdown(S.head(f"Puncak tahunan: {yp['tahun']} dengan {S.idn(yp['total'])} celah", "Jumlah celah yang masuk KEV per tahun"), unsafe_allow_html=True)
            show(small_line(yr["tahun"], yr["total"], "Jumlah CVE"), "vu_yline", 550, legend=False)

    with panel("insight"):
        st.markdown(S.head("Insight untuk keputusan"), unsafe_allow_html=True)
        st.markdown(
            S.insight(
                f"{S.esc(top1['vendor'])} paling banyak muncul dengan {S.idn(top1['total'])} celah ({S.dec(pct(top1['total'], total))}% dari total), {S.idn(top1['ransomware'])} di antaranya digunakan ransomware.",
                "Vendor dengan pengguna dan produk yang banyak kemungkinan menjadi sasaran yang lebih menarik bagi penyerang.",
                f"Paparan menumpuk di vendor teratas. Median batas waktu perbaikan hanya {med_txt}.",
                "Siapkan jalur perbaikan khusus untuk tiga vendor teratas dan dahulukan celah yang digunakan ransomware.",
            ),
            unsafe_allow_html=True,
        )


def page_eol():
    lc = db.lc_kpi(*F)
    ep = db.lc_eol_products(*F).head(10)
    if len(ep):
        names = ", ".join(f"{S.esc(r['Produk'])} {S.esc(nz(r['Cycle']))} ({S.idn(r['CVE di KEV'])} celah)" for _, r in ep.head(3).iterrows())
        ans = (f"Ada <b>{S.idn(lc['eol'])} celah</b> pada produk yang sudah tidak didukung vendor. Produk dengan celah terbanyak: <b>{names}</b>. "
               f"Selain itu, {S.idn(lc['unmarked'])} celah ada di produk tanpa tanggal EOL, jadi status dukungannya belum pasti.")
    else:
        ans = "Belum ada produk berstatus EOL pada filter ini. Perluas periode atau pilih semua vendor untuk melihat produk yang sudah tidak didukung vendor."
    hero(
        *QUESTIONS[2], ans,
        [(f"{S.idn(lc['eol'])} celah di produk EOL", "bad"), (f"{S.idn(lc['supported'])} di produk masih didukung", "info"), (f"{S.idn(lc['unmarked'])} tanpa tanggal EOL", "info")],
        "Celah terhubung ke data produk", f"{S.dec(pct(lc['matched'], total))}%", "Sebagian data", "warn",
        "Daftar lengkap produk EOL ada di grafik dan tabel di bagian bawah halaman ini, dan bisa diunduh ke Excel.",
    )
    warn_small()
    kpis(
        [
            ("Celah pada produk EOL", S.idn(lc["eol"]), "Produk sudah tidak didukung vendor", "hot", TIP["eol"]),
            ("Celah pada produk didukung", S.idn(lc["supported"]), "Produk masih didukung (belum EOL)", ""),
            ("Celah tanpa tanggal EOL", S.idn(lc["unmarked"]), "Bukan berarti produk aman", ""),
            ("Celah terhubung ke data produk", f"{S.dec(pct(lc['matched'], total))}%", f"{S.idn(lc['matched'])} dari {S.idn(total)} celah", "", TIP["match"]),
        ]
    )
    left, right = st.columns([2, 1])
    with left:
        with panel("lcvendor"):
            st.markdown(S.head(f"{S.dec(100 - pct(lc['matched'], total))}% celah belum bisa dicocokkan ke data produk", "Status dukungan produk pada 10 vendor dengan celah terbanyak"), unsafe_allow_html=True)
            lv = db.lc_vendor(*F)
            order = lv.groupby("vendor")["cve"].sum().sort_values(ascending=False).head(10).index.tolist()
            lvo = lv[lv["vendor"].isin(order)]
            fig = go.Figure()
            for stt, warna in S.STATUS.items():
                part = lvo[lvo["status"] == stt]
                if len(part):
                    fig.add_bar(x=arr(part["cve"]), y=arr(part["vendor"]), name=stt, orientation="h", marker_color=warna, hovertemplate="%{y}: %{x:,.0f} CVE<extra>" + stt + "</extra>")
            fig.update_layout(barmode="relative")
            fig.update_yaxes(categoryorder="array", categoryarray=order[::-1])
            fig.update_layout(xaxis_title="Jumlah CVE", yaxis_title=None, legend_title_text="")
            show(fig, "lc_vendor", 650, flip=True)
    with right:
        with panel("lcdonut"):
            st.markdown(S.head(f"{S.idn(lc['eol'])} celah ada di produk EOL", "Pembagian celah menurut status dukungan produk", pill="Risiko"), unsafe_allow_html=True)
            ls = db.lc_status(*F)
            donut(ls["status"].tolist(), ls["cve"].tolist(), "lc_donut", 250, S.idn(total), [S.STATUS.get(x, S.SLATE) for x in ls["status"]])
            gauge(pct(lc["matched"], total), "Tingkat pencocokan produk", "lc_gauge")

    a, b = st.columns([3, 2])
    with a:
        with panel("eolbar"):
            st.markdown(S.head("Produk yang sudah tidak didukung vendor (EOL)", "Diurutkan dari celah terbanyak. Hanya produk yang tercatat EOL di endoflife.date.", help_text=TIP["eol"]), unsafe_allow_html=True)
            if len(ep):
                d = ep.assign(label=ep["Produk"].astype(str) + " " + ep["Cycle"].astype(str)).sort_values("CVE di KEV")
                fig = hbar(d["CVE di KEV"], d["label"], S.NAVY)
                fig.update_layout(xaxis_title="Jumlah CVE", yaxis_title=None)
                show(fig, "lc_eolbar", 170 + 46 * len(d), legend=False, flip=True)
            else:
                st.markdown(S.callout("info", "Tidak ada produk berstatus EOL", "Perluas rentang tahun atau pilih semua vendor."), unsafe_allow_html=True)
    with b:
        with panel("eoltable"):
            st.markdown(S.head("Daftar produk EOL", "Tanggal EOL yang kosong tidak berarti produk masih didukung"), unsafe_allow_html=True)
            if len(ep):
                rows = [[S.esc(r["Produk"]), S.esc(nz(r["Cycle"])), "-" if pd.isna(r["Tanggal EOL"]) else f'<span class="nw">{pd.to_datetime(r["Tanggal EOL"]):%d/%m/%Y}</span>', S.idn(r["CVE di KEV"])] for _, r in ep.iterrows()]
                st.markdown(S.table(["Produk", "Siklus rilis", "Tanggal EOL", "Jumlah CVE"], rows), unsafe_allow_html=True)
                download(ep, "produk_eol")

    with panel("insight"):
        st.markdown(S.head("Insight untuk keputusan"), unsafe_allow_html=True)
        st.markdown(
            S.insight(
                f"Hanya {S.dec(pct(lc['matched'], total))}% celah yang terhubung ke data produk. Dari yang terhubung, {S.idn(lc['eol'])} celah ada pada produk EOL dan {S.idn(lc['unmarked'])} pada produk tanpa tanggal EOL.",
                "Nama produk di daftar KEV sering berbeda dengan endoflife.date, banyak produk tidak tercatat di sana, dan tanggal EOL sering kosong.",
                "Risiko produk usang bisa tidak terlihat karena celah yang tidak cocok tetap dihitung tetapi tidak punya status dukungan.",
                "Tambahkan alias produk, tinjau manual produk yang belum cocok, dan lengkapi inventaris aset agar status dukungan pasti.",
            ),
            unsafe_allow_html=True,
        )


def page_attack():
    at = db.at_kpi(*F)
    tc = db.at_tactic(*F)
    top_t = tc.iloc[0] if len(tc) else None
    top_k = db.at_tech(*F, n=1)
    t_txt = f"{S.esc(top_t['taktik'])}" if top_t is not None else "-"
    k_txt = f"{S.esc(top_k.iloc[0]['id'])} {S.esc(top_k.iloc[0]['nama'])}" if len(top_k) else "-"
    mapped = pct(at["cve"], total)
    hero(
        *QUESTIONS[3],
        f"Tujuan penyerang yang paling sering adalah <b>{t_txt}</b>" + (f" ({S.idn(top_t['cve'])} celah)" if top_t is not None else "") +
        f", dengan teknik teratas <b>{k_txt}</b>. Ada {S.idn(at['grup'])} kelompok penyerang yang terkait. "
        f"Data teknik baru tersedia untuk {S.dec(mapped)}% celah, jadi ini gambaran sebagian data.",
        [(f"{S.idn(at['teknik'])} teknik", "info"), (f"{S.idn(at['taktik'])} taktik", "info"), (f"{S.idn(at['grup'])} kelompok penyerang", "bad")],
        "Celah terpetakan ke ATT&CK", f"{S.dec(mapped)}%", "Sebagian data", "warn",
        "Klik batang taktik di bawah untuk melihat teknik yang dipakai pada tujuan tersebut.",
    )
    warn_small()
    kpis(
        [
            ("Celah terpetakan ke ATT&CK", S.idn(at["cve"]), f"{S.dec(mapped)}% dari total celah", "", TIP["attack"]),
            ("Teknik serangan", S.idn(at["teknik"]), "Teknik unik terkait", "", TIP["teknik"]),
            ("Taktik serangan", S.idn(at["taktik"]), "Taktik unik terkait", "", TIP["taktik"]),
            ("Kelompok penyerang", S.idn(at["grup"]), f"{S.idn(at['software'])} perangkat lunak terkait", "hot", TIP["grup"]),
        ]
    )
    sel_t = [str(x) for x in sel(f"at_tactic_{ver}", "y")]
    tactic = sel_t[0] if sel_t else ""
    left, right = st.columns([2, 1])
    with left:
        with panel("tech"):
            th = db.at_tech(*F, tactic=tactic, n=12)
            th["label"] = th["id"] + " " + th["nama"]
            first = f"{S.esc(th.iloc[0]['label'])}" if len(th) else "-"
            ttl = f"Pada taktik {S.esc(tactic)}, teknik tersering: {first}" if tactic else f"Teknik tersering: {first}"
            st.markdown(S.head(ttl, "12 teknik serangan dengan celah terbanyak" + (f" pada taktik {S.esc(tactic)}" if tactic else ". Klik taktik di bawah untuk menyaring.")), unsafe_allow_html=True)
            th_s = th.sort_values("cve")
            fig = hbar(th_s["cve"], th_s["label"], S.BLUE)
            fig.update_layout(xaxis_title="Jumlah CVE", yaxis_title=None)
            show(fig, "at_tech", 600, legend=False, flip=True)
    with right:
        with panel("cover"):
            st.markdown(S.head(f"Hanya {S.dec(mapped)}% celah punya data teknik", "Jenis hubungan celah dengan teknik serangan", pill="Sebagian data"), unsafe_allow_html=True)
            ty = db.at_type(*F)
            JENIS = {"exploitation_technique": "Teknik eksploitasi", "primary_impact": "Dampak utama", "secondary_impact": "Dampak lanjutan", "uncategorized": "Belum dikategorikan"}
            donut([JENIS.get(x, str(x).replace("_", " ").capitalize()) for x in ty["jenis"]], ty["cve"].tolist(), "at_type", 250, S.idn(at["cve"]))
            gauge(mapped, "Celah terpetakan ke ATT&CK", "at_gauge")

    a, b = st.columns(2)
    with a:
        with panel("tactic"):
            st.markdown(S.head(f"Tujuan tersering: {t_txt}", "Taktik = tujuan penyerang. Klik batang untuk menyaring teknik di atas, klik lagi untuk membatalkan.", pill="klik"), unsafe_allow_html=True)
            tc_s = tc.sort_values("cve")
            fig = hbar(tc_s["cve"], tc_s["taktik"], S.BLUE)
            fig.update_layout(xaxis_title="Jumlah CVE", yaxis_title=None)
            show(fig, f"at_tactic_{ver}", 520, legend=False, click=True, flip=True)
            sel_bar("Taktik dipilih", sel_t)
    with b:
        with panel("groups"):
            gp = db.at_groups(*F).sort_values("cve")
            g1 = gp.iloc[-1] if len(gp) else None
            st.markdown(S.head(f"{S.esc(g1['grup'])} paling banyak terkait: {S.idn(g1['cve'])} celah" if g1 is not None else "Kelompok penyerang", "Kelompok penyerang dengan celah terkait terbanyak", pill="Risiko"), unsafe_allow_html=True)
            fig = hbar(gp["cve"], gp["grup"], S.NAVY)
            fig.update_layout(xaxis_title="Jumlah CVE", yaxis_title=None)
            show(fig, "at_groups", 590, legend=False, flip=True)

    with panel("insight"):
        st.markdown(S.head("Insight untuk keputusan"), unsafe_allow_html=True)
        st.markdown(
            S.insight(
                f"Taktik serangan terbanyak adalah {t_txt} dan teknik teratas adalah {k_txt}. Pemetaan hanya ada untuk {S.dec(mapped)}% celah.",
                "Pemetaan celah ke teknik berasal dari dataset CTID yang tidak mencakup semua CVE, sehingga hasilnya gambaran sebagian data.",
                "Tim Threat Intelligence bisa menyorot teknik dominan, tetapi kesimpulan tidak boleh digeneralisasi ke seluruh celah.",
                "Pakai teknik dan taktik dominan sebagai dasar prioritas deteksi dan mitigasi, sambil memperbarui dataset pemetaan.",
            ),
            unsafe_allow_html=True,
        )


def page_quality():
    q = db.dq_checks()
    dash_total = int(db.kpi(y_min, y_max, (), "Semua")["total_cve"])
    checks = [
        ("Total CVE di dashboard (tanpa filter) sama dengan fact_vulnerability", int(q["fv_cve"]), dash_total),
        ("Jumlah CVE unik sama dengan jumlah baris fact_vulnerability", int(q["fv_rows"]), int(q["fv_cve"])),
        ("Baris tanpa vendor_key", 0, int(q["null_vendor"])),
        ("Foreign key vendor tanpa pasangan di dimensi", 0, int(q["orphan_vendor"])),
        ("Foreign key produk tanpa pasangan di dimensi", 0, int(q["orphan_product"])),
        ("Tanggal jatuh tempo lebih awal dari tanggal masuk", 0, int(q["due_before_added"])),
        ("Tanggal masuk di luar periode data (2021-11-03 s.d. 2026-10-08)", 0, int(q["out_range"])),
        ("CVE pemetaan ATT&CK yang tidak ada di daftar KEV", 0, int(q["map_not_kev"])),
        ("CVE lifecycle yang tidak ada di daftar KEV", 0, int(q["lc_not_kev"])),
    ]
    passed = sum(1 for _, e, a in checks if e == a)
    lc_all, at_all = db.lc_kpi(y_min, y_max, (), "Semua"), db.at_kpi(y_min, y_max, (), "Semua")
    failed = len(checks) - passed
    hero(
        "Apakah angka di dashboard", "sesuai dengan sumber dan Data Warehouse?",
        (f"<b>Semua {len(checks)} aturan validasi lolos.</b> Jumlah CVE di dashboard sama dengan tabel fakta, tidak ada kunci tanpa pasangan, dan tanggal konsisten."
         if failed == 0 else f"<b>{failed} dari {len(checks)} aturan validasi gagal.</b> Lihat tabel di bawah untuk aturan yang perlu diperbaiki."),
        [(f"Load terakhir run #{int(last_run)}", "info"), (f"{S.idn(q['fv_rows'])} baris fakta", "info")],
        "Pemeriksaan lulus", f"{passed}/{len(checks)}", "Semua lolos" if failed == 0 else f"{failed} gagal", "ok" if failed == 0 else "bad",
        "Pemeriksaan dihitung langsung dari Data Warehouse setiap kali halaman ini dibuka.",
    )
    kpis(
        [
                        ("Baris fact_vulnerability", S.idn(q["fv_rows"]), f"{S.idn(q['fv_cve'])} CVE unik", ""),
            ("Celah terhubung ke data produk", S.idn(q["lc_cve"]), "CVE di fact_product_lifecycle", ""),
            ("Load terakhir", f"Run #{int(last_run)}", fmt_ts(last_t) + " WITA", ""),
        ]
    )
    with panel("checks"):
        st.markdown(S.head("Hasil pemeriksaan kualitas data", "Dihitung langsung dari Data Warehouse setiap halaman dibuka"), unsafe_allow_html=True)
        rows = [[S.esc(n), S.idn(e), S.idn(v), S.badge("Lolos" if e == v else "Gagal", "ok" if e == v else "bad")] for n, e, v in checks]
        rows.append(["Baris tanpa product_key (hanya informasi)", "-", S.idn(q["null_product"]), S.badge("Info", "info")])
        st.markdown(S.table(["Pemeriksaan", "Diharapkan", "Aktual", "Hasil"], rows), unsafe_allow_html=True)
        st.markdown('<div class="note">Pada pemeriksaan jenis "tidak boleh ada", nilai diharapkan 0 berarti tidak ada satu pun baris yang melanggar aturan. Aktual 0 berarti aturan terpenuhi, bukan tabel kosong.</div>', unsafe_allow_html=True)
    with panel("rows"):
        st.markdown(S.head("Jumlah baris tiap tabel", "Isi Data Warehouse setelah load terakhir"), unsafe_allow_html=True)
        tr = [[r["tabel"], S.idn(r["baris"])] for _, r in db.dq_tables().iterrows()]
        half = (len(tr) + 1) // 2
        t1, t2 = st.columns(2)
        t1.markdown(S.table(["Tabel", "Baris"], tr[:half]), unsafe_allow_html=True)
        t2.markdown(S.table(["Tabel", "Baris"], tr[half:]), unsafe_allow_html=True)
    with panel("limits"):
        st.markdown(S.head("Keterbatasan data yang perlu dipahami", "Hal yang membatasi cara membaca angka di dashboard"), unsafe_allow_html=True)
        st.markdown(
            S.cards(
                [
                    ("Pencocokan produk", f"Hanya {S.dec(pct(lc_all['matched'], lc_all['total']))}% celah yang berhasil dihubungkan ke data siklus hidup produk."),
                    ("Tanggal EOL kosong", f"{S.idn(lc_all['unmarked'])} celah ada pada produk tanpa tanggal EOL. Tanggal kosong tidak berarti produk masih didukung."),
                    ("Pemetaan teknik", f"Pemetaan teknik serangan hanya tersedia untuk {S.dec(pct(at_all['cve'], lc_all['total']))}% celah, jadi analisis teknik adalah gambaran sebagian data."),
                    ("Waktu pengambilan", "Data siklus hidup produk diambil pada waktu berbeda dari daftar KEV, sehingga status EOL historis tidak selalu pasti."),
                ]
            ),
            unsafe_allow_html=True,
        )


def page_guide():
    hero(*QUESTIONS[5], ABOUT)
    with panel("howto"):
        st.markdown(S.head("Cara memakai dashboard", "Lima langkah, berlaku di semua halaman"), unsafe_allow_html=True)
        st.markdown(S.guide(HOWTO, col=True), unsafe_allow_html=True)
    with panel("faq"):
        st.markdown(S.head("Pertanyaan umum", "Klik pertanyaan untuk melihat jawabannya"), unsafe_allow_html=True)
        st.markdown(S.faq(FAQ), unsafe_allow_html=True)
    with panel("legend"):
        st.markdown(S.head("Arti warna", "Warna yang sama dipakai di semua halaman"), unsafe_allow_html=True)
        st.markdown(S.legend(), unsafe_allow_html=True)
    with panel("kpidef"):
        st.markdown(S.head("Asal setiap angka (data lineage)", "Rumus dan tabel sumber setiap KPI di Data Warehouse"), unsafe_allow_html=True)
        rows = [
            ["Celah dieksploitasi", "COUNT(DISTINCT cve_id)", "dw.fact_vulnerability"],
            ["Digunakan ransomware", "cve_id dengan ransomware_use = Known", "dw.fact_vulnerability"],
            ["Batas waktu perbaikan", "PERCENTILE_CONT(0.5) remediation_days", "dw.fact_vulnerability"],
            ["Celah pada produk EOL", "cve_id dengan lifecycle_status Sudah EOL", "dw.fact_product_lifecycle, dw.dim_lifecycle"],
            ["Celah terpetakan ke ATT&CK", "CVE terpetakan dibagi total CVE", "dw.fact_cve_attack_mapping"],
        ]
        st.markdown(S.table(["KPI", "Rumus", "Tabel sumber"], rows), unsafe_allow_html=True)
    with panel("gloss"):
        st.markdown(S.head("Glosarium", "Arti istilah yang muncul di dashboard"), unsafe_allow_html=True)
        half = (len(GLOSS) + 1) // 2
        g1, g2 = st.columns(2)
        g1.markdown(S.table(["Istilah", "Arti"], GLOSS[:half]), unsafe_allow_html=True)
        g2.markdown(S.table(["Istilah", "Arti"], GLOSS[half:]), unsafe_allow_html=True)
    with panel("sources"):
        st.markdown(S.head("Sumber data", "Data publik yang dibersihkan lalu dimuat ke Data Warehouse"), unsafe_allow_html=True)
        rows = [["CISA KEV", "Daftar celah yang dieksploitasi aktif"], ["endoflife.date", "Siklus hidup dan tanggal EOL produk"], ["MITRE ATT&CK", "Teknik, taktik, software, dan kelompok penyerang"], ["CTID", "Pemetaan CVE ke teknik ATT&CK"]]
        st.markdown(S.table(["Sumber", "Isi"], rows), unsafe_allow_html=True)

topbar()
with st.spinner("Memuat data dari Data Warehouse..."):
    if idx <= 3 and total == 0:
        hero(*QUESTIONS[idx], "Tidak ada celah yang cocok dengan kombinasi filter ini.")
        st.markdown(S.callout("warn", "Tidak ada data untuk kombinasi filter ini", "Longgarkan filter: perluas rentang tahun, kosongkan pilihan vendor, atau ubah status ransomware ke Semua. Atau tekan Reset filter di menu Filter lain."), unsafe_allow_html=True)
    else:
        [page_overview, page_vuln, page_eol, page_attack, page_quality, page_guide][idx]()

if st.session_state.pop("to_top", False):
    st.iframe(
        f"""<script>
        // halaman {idx}: kembali ke atas setelah pindah menu
        const d = window.parent.document;
        const m = d.querySelector('[data-testid="stMain"]') || d.querySelector('section.main');
        if (m) m.scrollTo({{top: 0}});
        window.parent.scrollTo({{top: 0}});
        </script>""",
        height=1,
    )

if "side_init" not in st.session_state:
    st.session_state["side_init"] = True
    try:
        st.iframe(
            """<script>
            const d = window.parent.document;
            if (window.parent.innerWidth < 1250) {
              const t = setInterval(() => {
                const b = d.querySelector('[data-testid="stSidebarCollapseButton"] button');
                if (b) { b.click(); clearInterval(t); }
              }, 150);
              setTimeout(() => clearInterval(t), 4000);
            }
            </script>""",
            height=1,
        )
    except Exception:
        pass