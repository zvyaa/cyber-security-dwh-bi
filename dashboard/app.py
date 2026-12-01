import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

import db
import style as S

st.set_page_config(page_title="Garda Aksara Siber | Cyber Risk Dashboard", page_icon="🛡️", layout="wide", initial_sidebar_state="auto")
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
ICONS = ["🏠", "🛡️", "📦", "🎯", "🧪", "📖"]
SUBS = [
    "Seberapa besar celah keamanan yang sudah dieksploitasi penyerang, dan ke mana prioritas perbaikan diarahkan?",
    "Vendor dan produk mana yang paling sering bermasalah, dan celah mana yang harus dikerjakan lebih dulu?",
    "Produk mana yang sudah tidak didukung vendor (EOL), dan berapa banyak celah yang menempel padanya?",
    "Teknik dan taktik serangan apa yang paling sering dipakai penyerang untuk memanfaatkan celah-celah ini?",
    "Apakah angka di dashboard sesuai dengan sumber dan Data Warehouse?",
    "Arti setiap angka, istilah, sumber data, dan cara memakai dashboard ini.",
]
RL = {"Semua": "Semua", "Known": "Ya (Known)", "Unknown": "Belum diketahui"}
T_ALL = "Semua celah"
T_RAN = "Dipakai ransomware"
RENAME = {"Masuk KEV": "Tanggal masuk KEV", "Ransomware": "Dipakai ransomware", "Batas remediasi (hari)": "Batas perbaikan (hari)"}
CFG = {"displayModeBar": False}

for key, val in {"f_year": (y_min, y_max), "f_vendor": [], "f_ransom": "Semua", "nav": PAGES[0], "sel_ver": 0}.items():
    if key not in st.session_state:
        st.session_state[key] = val


def go_page(p):
    st.session_state["nav"] = p


def reset_filters():
    st.session_state.update({"f_year": (y_min, y_max), "f_vendor": [], "f_ransom": "Semua"})
    st.session_state["sel_ver"] += 1


def preset_recent():
    st.session_state["f_year"] = (max(y_min, y_max - 1), y_max)


def preset_ransom():
    st.session_state["f_ransom"] = "Known"


def refresh_data():
    st.cache_data.clear()


def clear_selection():
    st.session_state["sel_ver"] += 1


with st.sidebar:
    st.markdown(S.brand(), unsafe_allow_html=True)
    with st.container(key="nav"):
        for i, p in enumerate(PAGES):
            st.button(f"{ICONS[i]}  {p}", key=f"nav_{p}", on_click=go_page, args=(p,), type="primary" if st.session_state["nav"] == p else "secondary", use_container_width=True)
    st.markdown('<div class="side-h">Filter</div>', unsafe_allow_html=True)
    st.slider("Periode (tahun masuk KEV)", y_min, y_max, key="f_year", help="Tahun saat celah dimasukkan ke daftar celah yang terbukti dieksploitasi (KEV).")
    st.multiselect("Vendor", vendor_list, key="f_vendor", placeholder="Semua vendor", help="Kosongkan untuk semua vendor.")
    st.segmented_control("Dipakai ransomware?", list(RL), key="f_ransom", format_func=RL.get, help="Ya (Known) = tercatat dipakai kampanye ransomware.")
    a, b = st.columns(2)
    a.button("Reset", on_click=reset_filters, use_container_width=True, help="Kembalikan semua filter ke awal")
    b.button("Muat ulang", on_click=refresh_data, use_container_width=True, help="Ambil ulang data dari Data Warehouse")
    c, d = st.columns(2)
    c.button("2 tahun terakhir", on_click=preset_recent, use_container_width=True)
    d.button("Ransomware saja", on_click=preset_ransom, use_container_width=True)
    st.markdown('<div class="side-h">Arti warna</div>', unsafe_allow_html=True)
    st.markdown(S.legend(), unsafe_allow_html=True)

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
    st.plotly_chart(fig, key=key, use_container_width=True, config=CFG, theme=None, **kw)


def show(fig, key, h, legend=True, click=False, flip=False):
    S.style_fig(fig, h, legend)
    if flip:
        fig.update_yaxes(showgrid=False)
        fig.update_xaxes(showgrid=True, gridcolor="#B9C5D6")
    plot(fig, key, **(dict(on_select="rerun", selection_mode="points") if click else {}))


def donut(names, vals, key, h, center, colors=None):
    tot = sum(vals) or 1
    labels = [f"{n} · {S.dec(v / tot * 100)}%" for n, v in zip(names, vals)]
    fig = go.Figure(go.Pie(labels=labels, values=vals, hole=0.64, sort=False, textinfo="none", marker=dict(colors=colors or S.SEQ, line=dict(color=S.PANEL, width=3))))
    fig.add_annotation(text=f"<b>{center}</b>", showarrow=False, font=dict(size=22, color=S.NAVY))
    n = len(names)
    S.style_fig(fig, h + 26 * n)
    fig.update_layout(margin=dict(l=8, r=8, t=16, b=26 * n + 16), legend=dict(orientation="v", x=0.5, xanchor="center", y=-0.02, yanchor="top", font=dict(size=13, color=S.TEXT)))
    plot(fig, key)


def gauge(value, label, key):
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=float(value),
            number=dict(suffix="%", valueformat=".1f", font=dict(size=38, color=S.NAVY)),
            title=dict(text=label, font=dict(size=15, color=S.TEXT)),
            gauge=dict(axis=dict(range=[0, 100], visible=False), bar=dict(color=S.BLUE, thickness=1), bgcolor=S.INK, borderwidth=0),
        )
    )
    fig.update_layout(height=220, margin=dict(l=20, r=20, t=50, b=10), paper_bgcolor="rgba(0,0,0,0)", separators=",.", font=dict(family="Plus Jakarta Sans, Segoe UI, sans-serif"))
    plot(fig, key)


def kpis(items):
    for col, it in zip(st.columns(len(items)), items):
        col.markdown(S.kpi(*it), unsafe_allow_html=True)
    st.write("")


def sel_bar(label, items):
    if items:
        a, b = st.columns([4, 1])
        a.markdown(S.chips([(label, ", ".join(map(str, items)))]), unsafe_allow_html=True)
        b.button("Hapus pilihan", on_click=clear_selection, key=f"clr_{label}", use_container_width=True)


def grouped(df, x, col_a, col_b, horizontal=False):
    fig = go.Figure()
    kw = dict(orientation="h") if horizontal else {}
    xa, ya = (df[col_a], df[x]) if horizontal else (df[x], df[col_a])
    xb, yb = (df[col_b], df[x]) if horizontal else (df[x], df[col_b])
    fig.add_bar(x=xa, y=ya, name=T_ALL, marker_color=S.BLUE, **kw)
    fig.add_bar(x=xb, y=yb, name=T_RAN, marker_color=S.NAVY, **kw)
    fig.update_layout(barmode="group")
    return fig


def small_line(xs, ys, title_y):
    fig = go.Figure(go.Scatter(x=xs, y=ys, mode="lines+markers", line=dict(color=S.BLUE, width=3, shape="spline"), marker=dict(size=9, color=S.BLUE, line=dict(color="#FFFFFF", width=2))))
    fig.update_yaxes(title=title_y)
    return fig


def topbar(search):
    a, b = st.columns([3, 2])
    q = ""
    if search:
        q = a.text_input("Cari", key="q_top", placeholder="Cari CVE, produk, atau nama celah...", label_visibility="collapsed")
    b.markdown(f'<div class="topr"><span class="pill"><span class="dot"></span>Data diperbarui {S.esc(fmt_ts(last_t))}</span><span class="avatar">GA</span></div>', unsafe_allow_html=True)
    return q.strip()


def page_overview(q):
    lc, at = db.lc_kpi(*F), db.at_kpi(*F)
    rn = int(k["ransom"])
    avg = k["avg_rem"]
    avg_txt = "-" if pd.isna(avg) else f"{avg:.0f} hari"
    kpis(
        [
            ("Celah dieksploitasi", S.idn(total), "CVE unik di daftar KEV", "main"),
            ("Dipakai ransomware", S.idn(rn), f"{S.dec(pct(rn, total))}% dari total celah", "hot"),
            ("Batas waktu perbaikan", avg_txt, "rata-rata dari tanggal masuk ke jatuh tempo", ""),
            ("Celah pada produk EOL", S.idn(lc["eol"]), f"{S.dec(pct(lc['eol'], total))}% dari total celah", "hot"),
            ("Celah terpetakan ke ATT&CK", f"{S.dec(pct(at['cve'], total))}%", f"{S.idn(at['cve'])} CVE punya pemetaan teknik", ""),
        ]
    )
    years = [str(y) for y in sel(f"ov_year_{ver}", "x")]
    pick = tuple(str(v) for v in sel(f"ov_vend_{ver}", "x"))
    yr = db.yearly(*F)
    yr["tahun"] = yr["tahun"].astype(int).astype(str)
    mo = db.monthly(*F)
    mo["bulan"] = mo["bulan"].astype(str).str.strip()
    mv = mo[mo["bulan"].str[:4].isin(years)] if years else mo

    left, right = st.columns([2, 1])
    with left:
        with panel("trend"):
            sub = "Tahun dipilih: " + ", ".join(years) if years else "Seluruh periode terpilih"
            st.markdown(S.head("Tren bulanan celah dieksploitasi", sub, big=f"{S.idn(total)}<small>celah</small>"), unsafe_allow_html=True)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=mv["bulan"], y=mv["total"], name=T_ALL, mode="lines", line=dict(color=S.BLUE, width=3.5, shape="spline"), fill="tozeroy", fillcolor="rgba(30,115,200,0.22)"))
            fig.add_trace(go.Scatter(x=mv["bulan"], y=mv["ransomware"], name=T_RAN, mode="lines", line=dict(color=S.NAVY, width=2.5, shape="spline")))
            if len(mv):
                top = mv.loc[mv["total"].idxmax()]
                fig.add_trace(go.Scatter(x=[top["bulan"]], y=[top["total"]], mode="markers+text", text=[str(int(top["total"]))], textposition="top center", showlegend=False, marker=dict(size=14, color=S.BLUE, line=dict(color="#FFFFFF", width=3))))
            show(fig, "ov_trend", 380)
            st.markdown('<div class="note">Lonjakan di awal periode kemungkinan besar karena daftar KEV baru dibuka dan langsung memuat banyak celah lama, jadi belum tentu berarti serangan melonjak.</div>', unsafe_allow_html=True)
    with right:
        with panel("share"):
            st.markdown(S.head("Porsi per vendor", pill="Top 7"), unsafe_allow_html=True)
            tv = db.vendors_top(*F, n=7)
            rest = total - int(tv["total"].sum())
            names = tv["vendor"].tolist() + (["Vendor lain"] if rest > 0 else [])
            vals = tv["total"].tolist() + ([rest] if rest > 0 else [])
            donut(names, vals, "ov_share", 250, S.idn(total), S.SEQ[:7] + [S.SLATE])
            gauge(pct(rn, total), T_RAN, "ov_gauge")

    c1, c2 = st.columns(2)
    with c1:
        with panel("yearly"):
            st.markdown(S.head("Celah per tahun", "Klik batang tahun untuk memfokuskan tren di atas", pill="Ransomware"), unsafe_allow_html=True)
            show(grouped(yr, "tahun", "total", "ransomware"), f"ov_year_{ver}", 340, click=True)
            sel_bar("Tahun dipilih", years)
    with c2:
        with panel("vend"):
            st.markdown(S.head("Vendor teratas", "Klik batang vendor untuk memfilter tabel di bawah"), unsafe_allow_html=True)
            fig = grouped(db.vendors_top(*F, n=8), "vendor", "total", "ransomware")
            fig.update_xaxes(tickangle=-25)
            show(fig, f"ov_vend_{ver}", 340, click=True)
            sel_bar("Vendor dipilih", pick)

    t, u = st.columns([2, 1])
    with t:
        with panel("recent"):
            st.markdown(S.head("Celah terbaru", "Mengikuti filter, kolom pencarian, dan vendor yang kamu klik"), unsafe_allow_html=True)
            df = db.cve_list(*F, pick, q).head(8)
            if len(df):
                rows = [[S.esc(r["CVE"]), S.esc(nz(r["Vendor"])), S.esc(nz(r["Produk"])), pd.to_datetime(r["Masuk KEV"]).strftime("%d/%m/%Y"), S.badge("Known", "bad") if str(r["Ransomware"]).lower() == "known" else S.badge("Unknown", "info")] for _, r in df.iterrows()]
                st.markdown(S.table(["CVE", "Vendor", "Produk", "Tanggal masuk KEV", "Dipakai ransomware"], rows), unsafe_allow_html=True)
            else:
                st.markdown(S.callout("info", "Tidak ada celah yang cocok", "Hapus kata pencarian atau pilihan vendor pada grafik untuk melihat data lagi."), unsafe_allow_html=True)
    with u:
        with panel("ratio"):
            st.markdown(S.head("Porsi ransomware per tahun", "Persentase celah yang dipakai ransomware"), unsafe_allow_html=True)
            show(small_line(yr["tahun"], yr["ransomware"] / yr["total"] * 100, "%"), "ov_ratio", 330, legend=False)

    peak = yr.loc[yr["total"].idxmax()]
    top3 = ", ".join(S.esc(x) for x in db.vendors_top(*F, n=3)["vendor"])
    with panel("insight"):
        st.markdown(S.head("Insight untuk keputusan"), unsafe_allow_html=True)
        st.markdown(
            S.insight(
                f"{S.idn(total)} celah dieksploitasi pada {y1}–{y2}, puncaknya tahun {peak['tahun']} ({S.idn(peak['total'])} celah). {S.dec(pct(rn, total))}% dipakai ransomware.",
                "Jumlah per tahun dipengaruhi cara CISA memasukkan celah ke daftar, termasuk pemuatan awal daftar, sehingga tren perlu dibaca hati-hati.",
                f"Beban kerja tim keamanan tidak merata antar tahun, dan celah yang dipakai ransomware berisiko bisnis lebih tinggi. Tiga vendor teratas: {top3}.",
                f"Dahulukan celah yang dipakai ransomware dan produk dari vendor teratas, dengan target perbaikan mengikuti batas rata-rata {avg_txt}.",
            ),
            unsafe_allow_html=True,
        )


def page_vuln(q):
    rn = int(k["ransom"])
    rem = db.remediation(*F)
    tv = db.vendors_top(*F, n=15)
    kpis(
        [
            ("Celah terfilter", S.idn(total), "CVE unik", "main"),
            ("Vendor terdampak", S.idn(k["vendors"]), "vendor unik", ""),
            ("Produk terdampak", S.idn(k["products"]), "produk unik", ""),
            ("Dipakai ransomware", S.idn(rn), f"{S.dec(pct(rn, total))}% dari total celah", "hot"),
        ]
    )
    pick = tuple(str(v) for v in sel(f"vu_vend_{ver}", "y"))
    left, right = st.columns([2, 1])
    with left:
        with panel("vend"):
            st.markdown(S.head("15 vendor dengan celah terbanyak", "Klik batang vendor untuk memfilter daftar CVE di bawah", big=f"{S.idn(k['vendors'])}<small>vendor</small>"), unsafe_allow_html=True)
            show(grouped(tv.sort_values("total"), "vendor", "total", "ransomware", True), f"vu_vend_{ver}", 700, click=True, flip=True)
            sel_bar("Vendor dipilih", pick)
    with right:
        with panel("split"):
            st.markdown(S.head("Dipakai ransomware?", pill="Risiko"), unsafe_allow_html=True)
            donut(["Ya (Known)", "Belum diketahui"], [rn, total - rn], "vu_don", 250, S.idn(total), [S.NAVY, S.BLUE])
            gauge(pct(tv["total"].head(3).sum(), total), "Porsi 3 vendor teratas", "vu_gauge")

    a, b = st.columns(2)
    with a:
        with panel("prod"):
            st.markdown(S.head("12 produk teratas"), unsafe_allow_html=True)
            pr = db.products_top(*F, n=12).sort_values("total")
            fig = px.bar(pr, x="total", y="produk", orientation="h", color="total", color_continuous_scale=S.SCALE)
            fig.update_layout(coloraxis_showscale=False, xaxis_title="Jumlah CVE", yaxis_title=None)
            show(fig, "vu_prod", 420, legend=False, flip=True)
    with b:
        with panel("remed"):
            med = float(rem["hari"].median()) if len(rem) else None
            big = f"{S.dec(med, 0)}<small>hari (median)</small>" if med is not None else ""
            st.markdown(S.head("Batas waktu perbaikan", "Hari dari tanggal masuk KEV sampai jatuh tempo", pill="Alert", big=big), unsafe_allow_html=True)
            if med is not None:
                fig = px.histogram(rem, x="hari", nbins=25, color_discrete_sequence=[S.BLUE])
                fig.add_vline(x=med, line_color=S.ORANGE, line_dash="dash", line_width=3)
                fig.update_layout(xaxis_title="Hari", yaxis_title="Jumlah CVE", bargap=0.08)
                show(fig, "vu_hist", 420, legend=False)

    t, u = st.columns([2, 1])
    with t:
        with panel("cvelist"):
            st.markdown(S.head("Daftar celah (CVE)", "Mengikuti filter, kolom pencarian, dan vendor yang kamu klik"), unsafe_allow_html=True)
            df = db.cve_list(*F, pick, q).rename(columns=RENAME)
            if len(df):
                st.dataframe(df, use_container_width=True, hide_index=True, height=380, column_config={"Tanggal masuk KEV": st.column_config.DateColumn(format="DD/MM/YYYY")})
                st.download_button("Unduh CSV", df.to_csv(index=False).encode("utf-8"), "daftar_celah.csv", "text/csv")
            else:
                st.markdown(S.callout("info", "Tidak ada celah yang cocok", "Hapus kata pencarian atau pilihan vendor pada grafik."), unsafe_allow_html=True)
    with u:
        with panel("yline"):
            st.markdown(S.head("Tren tahunan"), unsafe_allow_html=True)
            yr = db.yearly(*F)
            show(small_line(yr["tahun"].astype(int).astype(str), yr["total"], "Jumlah CVE"), "vu_yline", 440, legend=False)

    top1 = tv.iloc[0]
    with panel("insight"):
        st.markdown(S.head("Insight untuk keputusan"), unsafe_allow_html=True)
        st.markdown(
            S.insight(
                f"{S.esc(top1['vendor'])} paling banyak muncul dengan {S.idn(top1['total'])} celah ({S.dec(pct(top1['total'], total))}% dari total), {S.idn(top1['ransomware'])} di antaranya dipakai ransomware.",
                "Vendor dengan pengguna dan produk yang banyak kemungkinan menjadi sasaran yang lebih menarik bagi penyerang.",
                f"Paparan menumpuk di vendor teratas. Median batas waktu perbaikan hanya {S.dec(med, 0) if med is not None else '-'} hari.",
                "Siapkan jalur perbaikan khusus untuk tiga vendor teratas dan dahulukan celah yang dipakai ransomware.",
            ),
            unsafe_allow_html=True,
        )


def page_eol():
    lc = db.lc_kpi(*F)
    kpis(
        [
            ("Celah terhubung ke data produk", f"{S.dec(pct(lc['matched'], total))}%", f"{S.idn(lc['matched'])} dari {S.idn(total)} celah", "main"),
            ("Celah pada produk EOL", S.idn(lc["eol"]), "produk tanpa dukungan vendor", "hot"),
            ("Celah pada produk didukung", S.idn(lc["supported"]), "produk belum EOL", ""),
            ("Celah tanpa tanggal EOL", S.idn(lc["unmarked"]), "bukan berarti produk aman", ""),
        ]
    )
    left, right = st.columns([2, 1])
    with left:
        with panel("lcvendor"):
            st.markdown(S.head("Status dukungan per vendor", "Sepuluh vendor dengan celah terbanyak", big=f"{S.dec(pct(lc['matched'], total))}%<small>terhubung</small>"), unsafe_allow_html=True)
            lv = db.lc_vendor(*F)
            order = lv.groupby("vendor")["cve"].sum().sort_values(ascending=False).head(10).index.tolist()
            fig = px.bar(lv[lv["vendor"].isin(order)], x="cve", y="vendor", color="status", orientation="h", color_discrete_map=S.STATUS, category_orders={"vendor": order[::-1]})
            fig.update_layout(xaxis_title="Jumlah CVE", yaxis_title=None, legend_title_text="")
            show(fig, "lc_vendor", 520, flip=True)
    with right:
        with panel("lcdonut"):
            st.markdown(S.head("Status dukungan produk", pill="Risiko"), unsafe_allow_html=True)
            ls = db.lc_status(*F)
            donut(ls["status"].tolist(), ls["cve"].tolist(), "lc_donut", 250, S.idn(total), [S.STATUS.get(s, S.SLATE) for s in ls["status"]])
            gauge(pct(lc["matched"], total), "Tingkat pencocokan produk", "lc_gauge")

    ep = db.lc_eol_products(*F).head(10)
    a, b = st.columns(2)
    with a:
        with panel("eolbar"):
            st.markdown(S.head("Produk EOL dengan celah terbanyak"), unsafe_allow_html=True)
            if len(ep):
                d = ep.assign(label=ep["Produk"].astype(str) + " " + ep["Cycle"].astype(str)).sort_values("CVE di KEV")
                fig = px.bar(d, x="CVE di KEV", y="label", orientation="h", color="CVE di KEV", color_continuous_scale=S.SCALE)
                fig.update_layout(coloraxis_showscale=False, xaxis_title="Jumlah CVE", yaxis_title=None)
                show(fig, "lc_eolbar", 440, legend=False, flip=True)
            else:
                st.markdown(S.callout("info", "Tidak ada produk berstatus EOL", "Perluas rentang tahun atau pilih semua vendor."), unsafe_allow_html=True)
    with b:
        with panel("eoltable"):
            st.markdown(S.head("Daftar produk EOL", "Tanggal EOL yang kosong tidak berarti produk masih didukung"), unsafe_allow_html=True)
            if len(ep):
                rows = [[S.esc(r["Produk"]), S.esc(nz(r["Cycle"])), "-" if pd.isna(r["Tanggal EOL"]) else pd.to_datetime(r["Tanggal EOL"]).strftime("%d/%m/%Y"), S.idn(r["CVE di KEV"])] for _, r in ep.iterrows()]
                st.markdown(S.table(["Produk", "Siklus rilis", "Tanggal EOL", "Jumlah CVE"], rows), unsafe_allow_html=True)
                st.download_button("Unduh CSV", ep.to_csv(index=False).encode("utf-8"), "produk_eol.csv", "text/csv")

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
    kpis(
        [
            ("Celah terpetakan ke ATT&CK", S.idn(at["cve"]), f"{S.dec(pct(at['cve'], total))}% dari total celah", "main"),
            ("Teknik serangan", S.idn(at["teknik"]), "teknik unik terkait", ""),
            ("Taktik serangan", S.idn(at["taktik"]), "taktik unik terkait", ""),
            ("Kelompok penyerang", S.idn(at["grup"]), f"{S.idn(at['software'])} perangkat lunak terkait", "hot"),
        ]
    )
    tc = db.at_tactic(*F)
    sel_t = [str(x) for x in sel(f"at_tactic_{ver}", "y")]
    tactic = sel_t[0] if sel_t else ""
    left, right = st.columns([2, 1])
    with left:
        with panel("tech"):
            ttl = f"Teknik teratas pada taktik {S.esc(tactic)}" if tactic else "Teknik teratas (semua taktik)"
            st.markdown(S.head(ttl, "Pilih taktik di panel bawah untuk menyaring", big=f"{S.idn(at['teknik'])}<small>teknik</small>"), unsafe_allow_html=True)
            th = db.at_tech(*F, tactic=tactic, n=12)
            th["label"] = th["id"] + " " + th["nama"]
            fig = px.bar(th.sort_values("cve"), x="cve", y="label", orientation="h", color="cve", color_continuous_scale=S.SCALE)
            fig.update_layout(coloraxis_showscale=False, xaxis_title="Jumlah CVE", yaxis_title=None)
            show(fig, "at_tech", 520, legend=False, flip=True)
    with right:
        with panel("cover"):
            st.markdown(S.head("Jenis pemetaan", pill="Sebagian data"), unsafe_allow_html=True)
            ty = db.at_type(*F)
            donut(ty["jenis"].tolist(), ty["cve"].tolist(), "at_type", 250, S.idn(at["cve"]))
            gauge(pct(at["cve"], total), "Celah terpetakan ke ATT&CK", "at_gauge")

    a, b = st.columns(2)
    with a:
        with panel("tactic"):
            st.markdown(S.head("Celah per taktik serangan", "Klik batang untuk menyaring daftar teknik di atas"), unsafe_allow_html=True)
            fig = px.bar(tc.sort_values("cve"), x="cve", y="taktik", orientation="h", color="cve", color_continuous_scale=S.SCALE)
            fig.update_layout(coloraxis_showscale=False, xaxis_title="Jumlah CVE", yaxis_title=None)
            show(fig, f"at_tactic_{ver}", 460, legend=False, click=True, flip=True)
            sel_bar("Taktik dipilih", sel_t)
    with b:
        with panel("groups"):
            st.markdown(S.head("Kelompok penyerang yang paling banyak terkait", pill="Risiko"), unsafe_allow_html=True)
            gp = db.at_groups(*F).sort_values("cve")
            fig = px.bar(gp, x="cve", y="grup", orientation="h", color_discrete_sequence=[S.NAVY])
            fig.update_layout(xaxis_title="Jumlah CVE", yaxis_title=None)
            show(fig, "at_groups", 460, legend=False, flip=True)

    top_t = tc.iloc[0] if len(tc) else None
    top_k = db.at_tech(*F, n=1)
    t_txt = f"{S.esc(top_t['taktik'])} ({S.idn(top_t['cve'])} celah)" if top_t is not None else "-"
    k_txt = f"{S.esc(top_k.iloc[0]['id'])} {S.esc(top_k.iloc[0]['nama'])}" if len(top_k) else "-"
    with panel("insight"):
        st.markdown(S.head("Insight untuk keputusan"), unsafe_allow_html=True)
        st.markdown(
            S.insight(
                f"Taktik serangan terbanyak adalah {t_txt} dan teknik teratas adalah {k_txt}. Pemetaan hanya ada untuk {S.dec(pct(at['cve'], total))}% celah.",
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
    kpis(
        [
            ("Pemeriksaan lulus", f"{passed}/{len(checks)}", "aturan validasi data", "main"),
            ("Baris fact_vulnerability", S.idn(q["fv_rows"]), f"{S.idn(q['fv_cve'])} CVE unik", ""),
            ("Celah terhubung ke data produk", S.idn(q["lc_cve"]), "CVE di fact_product_lifecycle", ""),
            ("Load terakhir", f"Run #{int(last_run)}", fmt_ts(last_t) + " WITA", ""),
        ]
    )
    a, b = st.columns([3, 2])
    with a:
        with panel("checks"):
            st.markdown(S.head("Hasil pemeriksaan kualitas data", "Dihitung langsung dari Data Warehouse setiap halaman dibuka"), unsafe_allow_html=True)
            rows = [[S.esc(n), S.idn(e), S.idn(v), S.badge("Lolos" if e == v else "Gagal", "ok" if e == v else "bad")] for n, e, v in checks]
            rows.append(["Baris tanpa product_key (hanya informasi)", "-", S.idn(q["null_product"]), S.badge("Info", "info")])
            st.markdown(S.table(["Pemeriksaan", "Diharapkan", "Aktual", "Hasil"], rows), unsafe_allow_html=True)
            st.markdown('<div class="note">Pada pemeriksaan jenis "tidak boleh ada", nilai diharapkan 0 berarti tidak ada satu pun baris yang melanggar aturan. Aktual 0 berarti aturan terpenuhi, bukan tabel kosong.</div>', unsafe_allow_html=True)
    with b:
        with panel("rows"):
            st.markdown(S.head("Jumlah baris tiap tabel"), unsafe_allow_html=True)
            st.markdown(S.table(["Tabel", "Baris"], [[r["tabel"], S.idn(r["baris"])] for _, r in db.dq_tables().iterrows()]), unsafe_allow_html=True)
    with panel("limits"):
        st.markdown(S.head("Keterbatasan data yang perlu dipahami"), unsafe_allow_html=True)
        st.markdown(
            f'<div class="ins-t">1. Hanya {S.dec(pct(lc_all["matched"], lc_all["total"]))}% celah yang berhasil dihubungkan ke data siklus hidup produk.<br>'
            f'2. Sebanyak {S.idn(lc_all["unmarked"])} celah ada pada produk tanpa tanggal EOL, dan tanggal kosong tidak berarti produk masih didukung.<br>'
            f'3. Pemetaan teknik serangan hanya tersedia untuk {S.dec(pct(at_all["cve"], lc_all["total"]))}% celah, jadi analisis teknik adalah gambaran sebagian data.<br>'
            "4. Data siklus hidup produk diambil pada waktu berbeda dari daftar KEV, sehingga status EOL historis tidak selalu pasti.</div>",
            unsafe_allow_html=True,
        )


def page_guide():
    with panel("howto"):
        st.markdown(S.head("Cara memakai dashboard"), unsafe_allow_html=True)
        st.markdown(
            S.flow(
                [
                    ("1. Pilih halaman", "Pakai menu di sidebar. Tombol biru di sudut sidebar membuka dan menutupnya."),
                    ("2. Atur filter", "Pilih periode, vendor, dan status ransomware. Semua halaman ikut berubah."),
                    ("3. Klik grafik", "Klik batang tahun, vendor, atau taktik untuk melihat rincian."),
                    ("4. Kembali ke awal", "Tekan Hapus pilihan atau Reset kapan saja."),
                ]
            ),
            unsafe_allow_html=True,
        )
    with panel("kpidef"):
        st.markdown(S.head("Definisi KPI dan jejak angka (data lineage)", "Setiap angka bisa ditelusuri ke tabel sumbernya di Data Warehouse"), unsafe_allow_html=True)
        rows = [
            ["Celah dieksploitasi", "Jumlah celah keamanan unik yang terbukti dipakai penyerang", "COUNT(DISTINCT cve_id)", "dw.fact_vulnerability"],
            ["Dipakai ransomware", "Celah yang tercatat dipakai kampanye ransomware", "cve_id dengan ransomware_use = Known", "dw.fact_vulnerability"],
            ["Batas waktu perbaikan", "Rata-rata hari dari tanggal masuk KEV sampai jatuh tempo", "AVG(remediation_days)", "dw.fact_vulnerability"],
            ["Celah pada produk EOL", "Celah pada produk yang sudah tidak didukung vendor", "cve_id dengan lifecycle_status Sudah EOL", "dw.fact_product_lifecycle, dw.dim_lifecycle"],
            ["Celah terpetakan ke ATT&CK", "Persentase celah yang punya pemetaan ke teknik serangan", "CVE terpetakan dibagi total CVE", "dw.fact_cve_attack_mapping"],
        ]
        st.markdown(S.table(["KPI", "Artinya", "Rumus", "Tabel sumber"], rows), unsafe_allow_html=True)
    a, b = st.columns(2)
    with a:
        with panel("gloss"):
            st.markdown(S.head("Glosarium"), unsafe_allow_html=True)
            rows = [["CVE", "Nomor identitas publik untuk satu celah keamanan"], ["KEV", "Daftar celah yang terbukti dieksploitasi di dunia nyata (CISA)"], ["EOL", "Produk sudah tidak mendapat pembaruan keamanan dari vendor"], ["Remediasi", "Perbaikan celah, misalnya dengan memasang patch"], ["Ransomware", "Serangan yang mengunci data lalu meminta tebusan"], ["ATT&CK", "Basis pengetahuan teknik dan taktik penyerang dari MITRE"]]
            st.markdown(S.table(["Istilah", "Arti"], rows), unsafe_allow_html=True)
    with b:
        with panel("sources"):
            st.markdown(S.head("Sumber data"), unsafe_allow_html=True)
            rows = [["CISA KEV", "Daftar celah yang dieksploitasi aktif"], ["endoflife.date", "Siklus hidup dan tanggal EOL produk"], ["MITRE ATT&CK", "Teknik, taktik, software, dan kelompok penyerang"], ["CTID", "Pemetaan CVE ke teknik ATT&CK"]]
            st.markdown(S.table(["Sumber", "Isi"], rows), unsafe_allow_html=True)


q = topbar(idx in (0, 1))
st.markdown(S.hero(PAGES[idx], SUBS[idx]), unsafe_allow_html=True)
if idx <= 3:
    st.markdown(S.chips([("Periode", f"{y1}–{y2}"), ("Vendor", ", ".join(vendors) if vendors else "Semua"), ("Dipakai ransomware", RL[ransom]), ("Menampilkan", f"{S.idn(total)} dari {S.idn(all_total)} CVE")]), unsafe_allow_html=True)

with st.spinner("Memuat data dari Data Warehouse..."):
    if idx <= 3 and total == 0:
        st.markdown(S.callout("warn", "Tidak ada data untuk kombinasi filter ini", "Longgarkan filter: perluas rentang tahun, kosongkan pilihan vendor, atau ubah status ransomware ke Semua. Atau tekan Reset di sidebar."), unsafe_allow_html=True)
    else:
        if idx <= 3 and total < 30:
            st.markdown(S.callout("warn", "Jumlah data sangat sedikit", f"Hanya {total} celah yang cocok dengan filter, jadi pola yang terlihat belum tentu bisa dipercaya."), unsafe_allow_html=True)
        if idx == 0:
            page_overview(q)
        elif idx == 1:
            page_vuln(q)
        elif idx == 2:
            page_eol()
        elif idx == 3:
            page_attack()
        elif idx == 4:
            page_quality()
        else:
            page_guide()

if "side_init" not in st.session_state:
    st.session_state["side_init"] = True
    try:
        components.html(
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
            height=0,
        )
    except Exception:
        pass