"""
app.py
======
UI Streamlit untuk EventBot — Chatbot Manajemen Event & Konferensi.
Jalankan dengan: streamlit run app.py

Struktur halaman:
  - Sidebar  : Info bot, FSM state indicator, quick-reply buttons, statistik
  - Konten   : Tab Chat | Tab Daftar Event | Tab Panduan
"""

import streamlit as st
from FSM import EventFSM, State

# ─────────────────────────────────────────────────────────────
# KONFIGURASI HALAMAN
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="EventBot – Manajemen Event & Konferensi",
    page_icon="🎪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────────────────────
# CUSTOM CSS — Tema Gelap Ungu (sesuai desain referensi)
# ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Import Google Font ── */
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

/* ── Background utama ── */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #1a0533 0%, #0d0a1a 40%, #0c1a4d 100%);
    font-family: 'DM Sans', sans-serif;
}

/* ── Background sidebar ── */
[data-testid="stSidebar"] {
    background: rgba(24, 18, 43, 0.95) !important;
    border-right: 1px solid #2d2050;
}
[data-testid="stSidebar"] * { color: #e8e4f0 !important; }

/* ── Header utama ── */
[data-testid="stHeader"] {
    background: rgba(13, 10, 26, 0.8);
    backdrop-filter: blur(10px);
}

/* ── Judul halaman ── */
h1, h2, h3 {
    font-family: 'Syne', sans-serif !important;
    color: #f0ecfc !important;
}

/* ── Chat messages ── */
[data-testid="stChatMessage"] {
    background: rgba(36, 26, 61, 0.7) !important;
    border: 1px solid #2d2050 !important;
    border-radius: 14px !important;
    margin-bottom: 8px !important;
}

/* ── Chat input ── */
[data-testid="stChatInput"] {
    background: rgba(24, 18, 43, 0.9) !important;
    border: 1px solid #3d2f6b !important;
    border-radius: 30px !important;
    color: #f0ecfc !important;
}
[data-testid="stChatInput"]:focus {
    border-color: #7c5ce0 !important;
    box-shadow: 0 0 0 2px rgba(124, 92, 224, 0.25) !important;
}

/* ── Tombol utama ── */
.stButton > button {
    background: linear-gradient(135deg, #7c5ce0, #a855f7) !important;
    color: white !important;
    border: none !important;
    border-radius: 25px !important;
    font-weight: 500 !important;
    transition: opacity 0.2s, transform 0.2s !important;
    font-family: 'DM Sans', sans-serif !important;
}
.stButton > button:hover {
    opacity: 0.88 !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 20px rgba(124, 92, 224, 0.4) !important;
}

/* ── Tombol quick-reply (secondary) ── */
div[data-testid="stHorizontalBlock"] .stButton > button {
    background: rgba(124, 92, 224, 0.15) !important;
    border: 1px solid #3d2f6b !important;
    color: #a78bfa !important;
    border-radius: 20px !important;
    font-size: 0.82rem !important;
    padding: 0.3rem 0.8rem !important;
}
div[data-testid="stHorizontalBlock"] .stButton > button:hover {
    background: rgba(124, 92, 224, 0.3) !important;
    border-color: #7c5ce0 !important;
    transform: translateY(-1px) !important;
}

/* ── Metric cards ── */
[data-testid="stMetric"] {
    background: rgba(36, 26, 61, 0.8) !important;
    border: 1px solid #2d2050 !important;
    border-radius: 14px !important;
    padding: 16px !important;
    backdrop-filter: blur(8px);
}
[data-testid="stMetricLabel"] { color: #b09cd4 !important; font-size: 0.8rem !important; }
[data-testid="stMetricValue"] { color: #f0ecfc !important; font-family: 'Syne', sans-serif !important; }

/* ── Tab menu ── */
[data-testid="stTabs"] button {
    color: #b09cd4 !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 500 !important;
}
[data-testid="stTabs"] button[aria-selected="true"] {
    color: #a78bfa !important;
    border-bottom: 2px solid #7c5ce0 !important;
}

/* ── Info / warning / success box ── */
[data-testid="stInfo"] {
    background: rgba(124, 92, 224, 0.12) !important;
    border: 1px solid rgba(124, 92, 224, 0.35) !important;
    border-radius: 10px !important;
    color: #a78bfa !important;
}
[data-testid="stSuccess"] {
    background: rgba(16, 185, 129, 0.12) !important;
    border: 1px solid rgba(16, 185, 129, 0.35) !important;
    border-radius: 10px !important;
}
[data-testid="stWarning"] {
    background: rgba(245, 158, 11, 0.12) !important;
    border: 1px solid rgba(245, 158, 11, 0.35) !important;
    border-radius: 10px !important;
}

/* ── Divider ── */
hr { border-color: #2d2050 !important; }

/* ── Caption/small text ── */
.stCaption { color: #7460a8 !important; }

/* ── Expander ── */
[data-testid="stExpander"] {
    background: rgba(36, 26, 61, 0.6) !important;
    border: 1px solid #2d2050 !important;
    border-radius: 12px !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: #0d0a1a; }
::-webkit-scrollbar-thumb { background: #3d2f6b; border-radius: 10px; }

/* ── Teks markdown umum ── */
p, li, span, label { color: #c8bfe8; }
code {
    background: rgba(124, 92, 224, 0.2) !important;
    color: #a78bfa !important;
    border-radius: 4px !important;
    padding: 1px 5px !important;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# SESSION STATE — Inisialisasi FSM & history chat
# ─────────────────────────────────────────────────────────────
if "bot" not in st.session_state:
    st.session_state.bot = EventFSM()
    st.session_state.history = [
        {"role": "assistant", "content": st.session_state.bot.get_response()}
    ]

bot: EventFSM = st.session_state.bot  # alias pendek


# ─────────────────────────────────────────────────────────────
# HELPER — Label & warna FSM state untuk ditampilkan
# ─────────────────────────────────────────────────────────────
STATE_INFO = {
    State.IDLE           : ("⚪ IDLE",           "#888"),
    State.BROWSING       : ("🔵 BROWSING",        "#22d3ee"),
    State.COLLECT_NAME   : ("🟣 COLLECT NAME",    "#a78bfa"),
    State.COLLECT_EMAIL  : ("🟣 COLLECT EMAIL",   "#a78bfa"),
    State.COLLECT_PHONE  : ("🟣 COLLECT PHONE",   "#a78bfa"),
    State.CONFIRMING     : ("🟡 CONFIRMING",      "#fbbf24"),
    State.DONE           : ("🟢 DONE",            "#34d399"),
    State.CEK_STATUS     : ("🔵 CEK STATUS",      "#22d3ee"),
    State.CANCELLING     : ("🔴 CANCELLING",      "#f87171"),
    State.CANCEL_CONFIRM : ("🔴 CANCEL CONFIRM",  "#f87171"),
}


# ─────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────
with st.sidebar:
    # Logo & nama bot
    st.markdown("""
    <div style="text-align:center; padding: 20px 0 10px;">
        <div style="font-size:2.5rem; margin-bottom:8px;">🎪</div>
        <div style="font-family:'Syne',sans-serif; font-size:1.3rem; font-weight:700; color:#f0ecfc;">EventBot</div>
        <div style="font-size:0.78rem; color:#7460a8;">Manajemen Event & Konferensi</div>
    </div>
    """, unsafe_allow_html=True)
    st.divider()

    # ── FSM State Indicator ──
    state_label, state_color = STATE_INFO.get(bot.state, ("⚪ IDLE", "#888"))
    st.markdown(f"""
    <div style="background:rgba(36,26,61,0.8); border:1px solid #2d2050;
                border-radius:10px; padding:12px 14px; margin-bottom:12px;">
        <div style="font-size:0.72rem; color:#7460a8; margin-bottom:4px;">FSM STATE SAAT INI</div>
        <div style="font-weight:600; color:{state_color}; font-size:0.9rem;">{state_label}</div>
    </div>
    """, unsafe_allow_html=True)

    # ── Quick Reply Buttons ──
    qr = bot.get_quick_replies()
    if qr:
        st.markdown("<div style='font-size:0.75rem;color:#7460a8;margin-bottom:6px;'>PILIHAN CEPAT:</div>", unsafe_allow_html=True)
        cols_qr = st.columns(2)
        for i, label in enumerate(qr):
            with cols_qr[i % 2]:
                if st.button(label, key=f"qr_{i}_{label}", use_container_width=True):
                    st.session_state.history.append({"role": "user", "content": label})
                    bot.step(label)
                    st.session_state.history.append({"role": "assistant", "content": bot.get_response()})
                    st.rerun()

    st.divider()

    # ── Statistik Registrasi ──
    total_reg   = len(bot.registrations)
    total_events = len(bot.nlp.events)
    total_slots  = sum(ev['quota'] - ev['registered'] for ev in bot.nlp.events)

    st.markdown("<div style='font-size:0.75rem;color:#7460a8;margin-bottom:8px;'>STATISTIK SESSION</div>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.metric("📋 Pendaftaran", total_reg)
    with c2:
        st.metric("🎪 Event", total_events)
    st.metric("🪑 Total Sisa Kursi", total_slots)

    st.divider()

    # ── Tombol Reset ──
    if st.button("🔄 Reset Percakapan", use_container_width=True):
        bot.step("reset")
        st.session_state.history = [
            {"role": "assistant", "content": bot.get_response()}
        ]
        st.rerun()

    if st.button("🗑️ Hapus Semua Data Session", use_container_width=True):
        st.session_state.clear()
        st.rerun()

    st.markdown("""
    <div style='text-align:center; font-size:0.7rem; color:#7460a8; margin-top:16px;'>
        Ditenagai oleh <b>Finite State Automata</b>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# KONTEN UTAMA
# ─────────────────────────────────────────────────────────────
st.markdown("""
<h1 style="font-family:'Syne',sans-serif; font-size:2rem; margin-bottom:4px;">
    🎪 EventBot
</h1>
<p style="color:#b09cd4; margin-top:0; margin-bottom:0; font-size:0.95rem;">
    Platform Chatbot Manajemen Event &amp; Konferensi — Berbasis <em>Finite State Automata</em>
</p>
""", unsafe_allow_html=True)
st.divider()

# ── Tab Utama ──
tab_chat, tab_events, tab_guide = st.tabs([
    "💬 Chat EventBot",
    "📅 Daftar Event",
    "📖 Panduan Penggunaan"
])

# ══════════════════════════════════════════
# TAB 1: CHAT
# ══════════════════════════════════════════
with tab_chat:
    col_chat, col_info = st.columns([2, 1], gap="large")

    # ── Kolom Kiri: Chat Window ──
    with col_chat:
        chat_box = st.container(height=500, border=False)
        with chat_box:
            for msg in st.session_state.history:
                with st.chat_message(msg["role"], avatar="🤖" if msg["role"] == "assistant" else "👤"):
                    st.markdown(msg["content"])

    # ── Kolom Kanan: Info Pendaftaran Aktif ──
    with col_info:
        st.subheader("📌 Pendaftaran Saya")

        if bot.registrations:
            for code, reg in bot.registrations.items():
                ev = reg['event']
                with st.expander(f"{ev['emoji']} {reg['name']} — `{code}`", expanded=False):
                    st.markdown(f"**{ev['title']}**")
                    st.caption(f"📅 {ev['date']}  |  📍 {ev['location']}")
                    harga = "GRATIS" if ev['price'] == 0 else f"Rp {ev['price']:,}"
                    st.caption(f"💰 {harga}  |  📧 {reg['email']}")
                    st.caption(f"🕒 Didaftar: {reg['time']}")
                    st.success(f"✅ Status: {reg.get('status','AKTIF')}")
            st.divider()
            total_bayar = sum(
                r['event']['price'] for r in bot.registrations.values()
            )
            if total_bayar > 0:
                st.metric("💰 Total Biaya Terdaftar", f"Rp {total_bayar:,}")
        else:
            st.info("Belum ada pendaftaran dalam sesi ini.")

        st.divider()

        # Info event yang sedang dipilih (saat sedang isi form)
        if bot.selected_event and bot.state.name.startswith("COLLECT"):
            ev = bot.selected_event
            st.markdown("**✍️ Sedang Mendaftar:**")
            st.markdown(f"**{ev['emoji']} {ev['title']}**")
            st.caption(f"📅 {ev['date']}")
            harga = "GRATIS" if ev['price'] == 0 else f"Rp {ev['price']:,}"
            st.caption(f"💰 {harga}")

            # Progress bar pengisian data
            progress_map = {
                "COLLECT_NAME": 0.25, "COLLECT_EMAIL": 0.50,
                "COLLECT_PHONE": 0.75, "CONFIRMING": 1.0
            }
            pct = progress_map.get(bot.state.name, 0)
            st.markdown("**Progres pengisian data:**")
            st.progress(pct)
            st.caption(f"Langkah {int(pct*4)}/4")


# ══════════════════════════════════════════
# TAB 2: DAFTAR EVENT
# ══════════════════════════════════════════
with tab_events:
    st.header("📅 Semua Event Tersedia")
    st.markdown("Klik **Daftar Sekarang** atau ketik nomor event di chatbot untuk mendaftar.")
    st.write("")

    col1, col2 = st.columns(2)
    for i, ev in enumerate(bot.nlp.events):
        sisa  = ev['quota'] - ev['registered']
        penuh = sisa <= 0
        pct   = int((ev['registered'] / ev['quota']) * 100) if ev['quota'] > 0 else 0
        harga = "🎁 GRATIS" if ev['price'] == 0 else f"Rp {ev['price']:,}"

        with (col1 if i % 2 == 0 else col2):
            with st.container(border=True):
                # Header event
                st.markdown(
                    f"### {ev['emoji']} {ev['title']}",
                )
                # Badge kategori & tipe
                badge_color = "#7c5ce0" if not penuh else "#ef4444"
                status_label = "❌ PENUH" if penuh else f"✅ {sisa} Kursi Tersisa"

                st.markdown(
                    f"<span style='background:rgba(124,92,224,0.2);color:#a78bfa;"
                    f"padding:3px 10px;border-radius:20px;font-size:0.75rem;'>"
                    f"🏷️ {ev['category']}</span>&nbsp;"
                    f"<span style='background:rgba(6,182,212,0.15);color:#22d3ee;"
                    f"padding:3px 10px;border-radius:20px;font-size:0.75rem;'>"
                    f"📡 {ev['type']}</span>",
                    unsafe_allow_html=True
                )

                # Detail
                st.caption(f"📅 {ev['date']}  |  🕐 {ev['time']}")
                st.caption(f"📍 {ev['location']}")
                st.caption(f"🎤 Pembicara: {ev['speaker']}")
                st.markdown(f"*{ev['desc']}*")

                # Quota progress
                st.progress(pct / 100)
                st.caption(f"{ev['registered']}/{ev['quota']} pendaftar ({pct}%) — {status_label}")

                # Harga & tombol daftar
                harga_col, btn_col = st.columns([1, 1])
                with harga_col:
                    st.markdown(
                        f"<div style='font-family:Syne,sans-serif;font-size:1rem;"
                        f"font-weight:700;color:#a78bfa;padding-top:6px;'>{harga}</div>",
                        unsafe_allow_html=True
                    )
                with btn_col:
                    if not penuh:
                        if st.button(
                            f"Daftar ({i+1})",
                            key=f"daftar_{ev['id']}",
                            use_container_width=True
                        ):
                            # Kirim perintah ke chatbot seolah user memilih nomor event
                            msg_user = f"lihat event"
                            st.session_state.history.append({"role": "user", "content": msg_user})
                            bot.step(msg_user)
                            st.session_state.history.append({"role": "assistant", "content": bot.get_response()})

                            msg_pilih = str(i + 1)
                            st.session_state.history.append({"role": "user", "content": f"Pilih event {i+1}"})
                            bot.step(msg_pilih)
                            st.session_state.history.append({"role": "assistant", "content": bot.get_response()})
                            st.rerun()
                    else:
                        st.button("Penuh", key=f"penuh_{ev['id']}", disabled=True, use_container_width=True)


# ══════════════════════════════════════════
# TAB 3: PANDUAN
# ══════════════════════════════════════════
with tab_guide:
    st.header("📖 Panduan Penggunaan EventBot")
    st.write("")

    st.subheader("🚀 Cara Menggunakan Chatbot")
    steps = [
        ("1️⃣ Lihat Event", "Ketik **'lihat event'** atau klik tombol di sidebar. Bot akan menampilkan semua event yang tersedia beserta detail lengkapnya."),
        ("2️⃣ Pilih Event", "Ketik **nomor event** (1–6) untuk memilih. Bot akan menampilkan detail event dan memulai proses pendaftaran."),
        ("3️⃣ Isi Data Diri", "Ikuti panduan bot untuk mengisi **nama lengkap**, **email**, dan **nomor HP** secara bertahap. Setiap input divalidasi otomatis."),
        ("4️⃣ Konfirmasi", "Bot menampilkan ringkasan data Anda. Ketik **'Ya'** untuk konfirmasi atau **'Tidak'** untuk mengulang pengisian."),
        ("5️⃣ Kode Registrasi", "Setelah konfirmasi, Anda menerima **kode registrasi unik** (format: EVT-XXXXX). Simpan kode ini!"),
        ("6️⃣ Cek Status", "Ketik **'cek status'** lalu masukkan kode registrasi untuk melihat detail pendaftaran Anda."),
        ("7️⃣ Pembatalan", "Ketik **'batalkan'** lalu masukkan kode registrasi untuk membatalkan pendaftaran. Kuota otomatis dikembalikan."),
    ]
    for title, desc in steps:
        with st.expander(title):
            st.markdown(desc)

    st.divider()

    st.subheader("💬 Contoh Kata Kunci")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("**Navigasi:**")
        st.markdown("- `halo` / `mulai`\n- `lihat event`\n- `menu`\n- `kembali`\n- `selesai`")
    with c2:
        st.markdown("**Pendaftaran:**")
        st.markdown("- `1` hingga `6` (nomor event)\n- `ya` / `konfirmasi`\n- `tidak` / `ulang`\n- `bayar`")
    with c3:
        st.markdown("**Manajemen:**")
        st.markdown("- `cek status`\n- `batal` / `batalkan`\n- `reset` (mulai ulang)\n- `EVT-XXXXX` (kode)")

    st.divider()

    st.subheader("🧠 Diagram State FSM")
    st.markdown("Berikut alur state yang digunakan oleh mesin FSM EventBot:")

    st.markdown("""
    ```
    ┌──────────┐     lihat event      ┌──────────┐
    │   IDLE   │ ──────────────────► │ BROWSING │
    └──────────┘                      └──────────┘
         │                                 │ pilih nomor
    cek status                             ▼
         │                         ┌──────────────┐
         ▼                         │ COLLECT_NAME │
    ┌────────────┐                  └──────────────┘
    │ CEK_STATUS │                         │ nama valid
    └────────────┘                         ▼
         │                        ┌───────────────┐
    batal                         │ COLLECT_EMAIL │
         │                        └───────────────┘
         ▼                                │ email valid
    ┌────────────┐                        ▼
    │ CANCELLING │               ┌────────────────┐
    └────────────┘               │ COLLECT_PHONE  │
         │                       └────────────────┘
         ▼                                │ HP valid
    ┌────────────────┐                    ▼
    │ CANCEL_CONFIRM │            ┌────────────┐
    └────────────────┘            │ CONFIRMING │
         │ ya/tidak               └────────────┘
         ▼                               │ ya
       IDLE                              ▼
                                   ┌──────┐
                                   │ DONE │
                                   └──────┘
    ```
    """)

    st.divider()

    st.subheader("❓ FAQ")
    faqs = [
        ("Apakah data pendaftaran tersimpan permanen?",
         "Tidak. Data tersimpan di **session state** Streamlit — hanya bertahan selama browser terbuka. Untuk produksi, hubungkan dengan database (misal: SQLite atau PostgreSQL)."),
        ("Bagaimana jika event sudah penuh?",
         "Bot akan menginformasikan bahwa event sudah penuh dan mempersilakan memilih event lain. Kuota terpantau secara real-time."),
        ("Bisakah saya mendaftar ke lebih dari satu event?",
         "Ya! Setelah berhasil mendaftar ke satu event, pilih **'Lihat Event Lain'** untuk mendaftar ke event berikutnya."),
        ("Apakah validasi email/HP benar-benar diperiksa?",
         "Ya, bot menggunakan **regex validation** untuk email (format x@x.x) dan nomor HP (8–15 digit angka)."),
        ("Kenapa state FSM ditampilkan di sidebar?",
         "Ini adalah fitur edukasi — membantu memahami bagaimana mesin Finite State Automata bekerja di balik setiap percakapan."),
    ]
    for q, a in faqs:
        with st.expander(f"❓ {q}"):
            st.markdown(a)


# ─────────────────────────────────────────────────────────────
# CHAT INPUT — di luar tab agar selalu terlihat
# ─────────────────────────────────────────────────────────────
if prompt := st.chat_input("Ketik pesan Anda... (contoh: 'lihat event', 'cek status', atau nomor 1–6)"):
    # 1. Tambah pesan user ke history
    st.session_state.history.append({"role": "user", "content": prompt})

    # 2. Proses melalui FSM
    bot.step(prompt)
    reply = bot.get_response()

    # 3. Tambah respons bot ke history
    st.session_state.history.append({"role": "assistant", "content": reply})

    # 4. Refresh tampilan Streamlit
    st.rerun()