"""
FSM.py
======
Finite State Machine (FSM) untuk EventBot — Chatbot Manajemen Event & Konferensi.

DIAGRAM STATE:
  IDLE
   ├─[lihat event]──► BROWSING
   ├─[cek status]───► CEK_STATUS
   └─[batal]────────► CANCELLING

  BROWSING
   └─[pilih nomor]──► COLLECT_NAME ──► COLLECT_EMAIL ──► COLLECT_PHONE ──► CONFIRMING
                                                                                 ├─[ya]──► DONE
                                                                                 └─[tidak]──► COLLECT_NAME (ulang)

  DONE / CEK_STATUS / CANCELLING ──► IDLE (via 'lihat event' / 'selesai' / 'reset')

State CANCEL_CONFIRM: konfirmasi sebelum menghapus pendaftaran.
"""

from enum import Enum, auto
from datetime import datetime
from engine import NLPEngine


class State(Enum):
    IDLE          = auto()   # Menunggu perintah awal
    BROWSING      = auto()   # Menampilkan / memilih event
    COLLECT_NAME  = auto()   # Mengumpulkan nama peserta
    COLLECT_EMAIL = auto()   # Mengumpulkan email peserta
    COLLECT_PHONE = auto()   # Mengumpulkan nomor HP peserta
    CONFIRMING    = auto()   # Konfirmasi data sebelum simpan
    DONE          = auto()   # Pendaftaran berhasil
    CEK_STATUS    = auto()   # Mengecek status via kode
    CANCELLING    = auto()   # Memasukkan kode untuk batal
    CANCEL_CONFIRM= auto()   # Konfirmasi pembatalan


class EventFSM:
    """
    Mesin FSM utama EventBot.

    Atribut:
        state         : State saat ini
        nlp           : Instance NLPEngine (data event + NLP)
        selected_event: Dict event yang sedang dipilih user
        user_info     : Dict nama/email/HP yang sedang dikumpulkan
        registrations : Dict kode_registrasi → data pendaftaran (in-memory)
        response      : String respons terakhir untuk ditampilkan di UI
        quick_replies : List string pilihan cepat untuk UI chips
    """

    def __init__(self):
        self.state          = State.IDLE
        self.nlp            = NLPEngine()
        self.selected_event = None
        self.user_info      = {}
        self.registrations  = {}   # { "EVT-XXXXX": { event, name, email, phone, time, code } }
        self._cancel_code   = None
        self.response       = (
            "👋 Selamat datang di **EventBot** 🎪\n\n"
            "Saya bisa membantu Anda:\n"
            "- 📋 Lihat & pilih event\n"
            "- ✍️ Daftar ke event\n"
            "- 🔍 Cek status pendaftaran\n"
            "- ❌ Batalkan pendaftaran\n\n"
            "Ketik **'lihat event'** atau klik tombol di bawah untuk mulai!"
        )
        self.quick_replies  = ["Lihat Event", "Cek Status", "Batal Pendaftaran"]

    # ─────────────────────────────────────────────
    # PUBLIC: get_response & get_quick_replies
    # ─────────────────────────────────────────────
    def get_response(self) -> str:
        return self.response

    def get_quick_replies(self) -> list:
        return self.quick_replies

    # ─────────────────────────────────────────────
    # MAIN: step() — transisi state
    # ─────────────────────────────────────────────
    def step(self, user_input: str):
        """
        Menerima teks input user, menjalankan transisi state FSM,
        dan mengupdate self.response + self.quick_replies.
        """
        text   = user_input.strip()
        intent = self.nlp.detect_intent(text)

        # ── GLOBAL: Reset kapan saja ──────────────────
        if intent == "RESET":
            self._reset_all()
            return

        # ── STATE MACHINE ──────────────────────────────
        if self.state == State.IDLE:
            self._state_idle(text, intent)

        elif self.state == State.BROWSING:
            self._state_browsing(text, intent)

        elif self.state == State.COLLECT_NAME:
            self._state_collect_name(text)

        elif self.state == State.COLLECT_EMAIL:
            self._state_collect_email(text)

        elif self.state == State.COLLECT_PHONE:
            self._state_collect_phone(text)

        elif self.state == State.CONFIRMING:
            self._state_confirming(text, intent)

        elif self.state == State.DONE:
            self._state_done(text, intent)

        elif self.state == State.CEK_STATUS:
            self._state_cek_status(text, intent)

        elif self.state == State.CANCELLING:
            self._state_cancelling(text, intent)

        elif self.state == State.CANCEL_CONFIRM:
            self._state_cancel_confirm(text, intent)

    # ─────────────────────────────────────────────
    # STATE HANDLERS
    # ─────────────────────────────────────────────

    def _state_idle(self, text, intent):
        if intent in ("LIHAT_EVENT", "UNKNOWN"):
            self.state = State.BROWSING
            self.response = self.nlp.format_event_list()
            self.quick_replies = ["1", "2", "3", "4", "5", "6", "Cek Status"]
        elif intent == "CEK_STATUS":
            self.state = State.CEK_STATUS
            self.response = "🔍 Masukkan **kode registrasi** Anda (format: EVT-XXXXX):"
            self.quick_replies = ["Kembali ke Menu"]
        elif intent == "BATAL":
            self.state = State.CANCELLING
            self.response = "❌ Masukkan **kode registrasi** yang ingin dibatalkan:"
            self.quick_replies = ["Kembali ke Menu"]
        elif intent == "SELESAI":
            self.response = "😊 Terima kasih telah menggunakan **EventBot**! Sampai jumpa di event selanjutnya 🎪"
            self.quick_replies = ["Lihat Event", "Cek Status"]
        else:
            self.response = (
                "Halo! 👋 Ketik **'lihat event'** untuk melihat daftar event,\n"
                "atau pilih salah satu opsi di bawah."
            )
            self.quick_replies = ["Lihat Event", "Cek Status", "Batal Pendaftaran"]

    def _state_browsing(self, text, intent):
        # Cek apakah input adalah nomor 1–6
        if intent == "PILIH_NOMOR" or (text.isdigit() and 1 <= int(text) <= 6):
            nomor = int(text)
            ev    = self.nlp.get_event_by_index(nomor)
            if ev is None:
                self.response     = "Nomor event tidak valid. Pilih angka 1–6."
                self.quick_replies = ["1","2","3","4","5","6"]
                return

            sisa = ev['quota'] - ev['registered']
            if sisa <= 0:
                self.response = (
                    f"❌ Maaf, **{ev['title']}** sudah **PENUH** "
                    f"({ev['registered']}/{ev['quota']} peserta).\n\nSilakan pilih event lain."
                )
                self.quick_replies = ["1","2","3","4","5","6"]
            else:
                self.selected_event = ev
                self.state          = State.COLLECT_NAME
                self.response       = (
                    f"✅ Anda memilih:\n\n{self.nlp.format_event_detail(ev)}\n\n"
                    "---\n"
                    "Mari isi data pendaftaran Anda.\n\n"
                    "👤 Silakan masukkan **nama lengkap** Anda:"
                )
                self.quick_replies = []

        elif intent == "CEK_STATUS":
            self.state         = State.CEK_STATUS
            self.response      = "🔍 Masukkan kode registrasi Anda:"
            self.quick_replies = ["Kembali ke Menu"]

        elif intent == "BATAL":
            self.state         = State.CANCELLING
            self.response      = "❌ Masukkan kode registrasi yang ingin dibatalkan:"
            self.quick_replies = ["Kembali ke Menu"]

        elif intent in ("RESET", "SELESAI") or "kembali" in text.lower() or "menu" in text.lower():
            self._reset_all()

        else:
            self.response = (
                f"{self.nlp.format_event_list()}\n\n"
                "Ketik nomor event (1–6) untuk memilih."
            )
            self.quick_replies = ["1","2","3","4","5","6"]

    def _state_collect_name(self, text):
        if not self.nlp.is_valid_name(text):
            self.response = (
                "⚠️ Nama tidak valid.\n"
                "- Minimal 3 karakter\n"
                "- Hanya mengandung huruf dan spasi\n\n"
                "Silakan masukkan **nama lengkap** Anda:"
            )
        else:
            self.user_info['name'] = text.strip().title()
            self.state             = State.COLLECT_EMAIL
            self.response          = (
                f"✅ Nama: **{self.user_info['name']}**\n\n"
                "📧 Masukkan **alamat email** aktif Anda:"
            )
        self.quick_replies = []

    def _state_collect_email(self, text):
        if not self.nlp.is_valid_email(text):
            self.response = (
                "⚠️ Format email tidak valid.\n"
                "Contoh yang benar: `nama@email.com`\n\n"
                "Silakan masukkan email Anda:"
            )
        else:
            self.user_info['email'] = text.strip().lower()
            self.state              = State.COLLECT_PHONE
            self.response           = (
                f"✅ Email: **{self.user_info['email']}**\n\n"
                "📱 Masukkan **nomor HP/WhatsApp** aktif Anda:"
            )
        self.quick_replies = []

    def _state_collect_phone(self, text):
        if not self.nlp.is_valid_phone(text):
            self.response = (
                "⚠️ Format nomor HP tidak valid.\n"
                "- Hanya angka, minimal 8 digit\n"
                "- Contoh: `08123456789`\n\n"
                "Silakan masukkan nomor HP Anda:"
            )
        else:
            self.user_info['phone'] = text.strip()
            self.state              = State.CONFIRMING
            ev                      = self.selected_event
            harga = "GRATIS" if ev['price'] == 0 else f"Rp {ev['price']:,}"
            self.response = (
                "📋 **Konfirmasi Data Pendaftaran:**\n\n"
                f"🎪 **Event:** {ev['emoji']} {ev['title']}\n"
                f"📅 **Tanggal:** {ev['date']} | 🕐 {ev['time']}\n"
                f"📍 **Lokasi:** {ev['location']}\n"
                f"💰 **Biaya:** {harga}\n\n"
                f"👤 **Nama:** {self.user_info['name']}\n"
                f"📧 **Email:** {self.user_info['email']}\n"
                f"📱 **HP:** {self.user_info['phone']}\n\n"
                "Apakah data sudah benar?\n"
                "Ketik **YA** untuk konfirmasi atau **TIDAK** untuk mengulang."
            )
            self.quick_replies = ["Ya, Konfirmasi", "Tidak, Ulang Data"]

    def _state_confirming(self, text, intent):
        if intent == "YES":
            code = self.nlp.generate_registration_code()
            ev   = self.selected_event

            # Simpan pendaftaran ke dictionary in-memory
            self.registrations[code] = {
                "code"    : code,
                "event"   : ev,
                "name"    : self.user_info['name'],
                "email"   : self.user_info['email'],
                "phone"   : self.user_info['phone'],
                "time"    : datetime.now().strftime("%d/%m/%Y %H:%M"),
                "status"  : "AKTIF"
            }

            # Tambah jumlah pendaftar di data event
            ev['registered'] = min(ev['registered'] + 1, ev['quota'])

            self.state = State.DONE
            self.response = (
                "🎉 **Pendaftaran Berhasil!**\n\n"
                f"📌 **Kode Registrasi Anda:**\n"
                f"# `{code}`\n\n"
                "✅ Simpan kode ini untuk check-in di hari pelaksanaan!\n"
                f"📧 Konfirmasi telah dikirim ke: **{self.user_info['email']}**\n\n"
                f"Selamat, **{self.user_info['name']}**! "
                f"Sampai jumpa di {ev['emoji']} **{ev['title']}** 🎊"
            )
            self.quick_replies = ["Lihat Event Lain", "Cek Status", "Selesai"]

        elif intent == "NO":
            # Ulang dari pengumpulan nama
            self.user_info = {}
            self.state     = State.COLLECT_NAME
            self.response  = "🔄 Data direset. Silakan masukkan **nama lengkap** Anda kembali:"
            self.quick_replies = []

        else:
            self.response = (
                "Mohon jawab dengan **YA** untuk konfirmasi pendaftaran\n"
                "atau **TIDAK** untuk mengubah data."
            )
            self.quick_replies = ["Ya, Konfirmasi", "Tidak, Ulang Data"]

    def _state_done(self, text, intent):
        if intent == "LIHAT_EVENT":
            self.state          = State.BROWSING
            self.selected_event = None
            self.user_info      = {}
            self.response       = self.nlp.format_event_list()
            self.quick_replies  = ["1","2","3","4","5","6"]
        elif intent == "CEK_STATUS":
            self.state         = State.CEK_STATUS
            self.response      = "🔍 Masukkan kode registrasi Anda:"
            self.quick_replies = ["Kembali ke Menu"]
        elif intent in ("SELESAI", "RESET"):
            self._reset_all()
        else:
            self.response = (
                "Apa lagi yang bisa saya bantu?\n\n"
                "- Ketik **'lihat event'** untuk mendaftar event lain\n"
                "- Ketik **'cek status'** untuk melihat pendaftaran Anda\n"
                "- Ketik **'selesai'** untuk mengakhiri sesi"
            )
            self.quick_replies = ["Lihat Event Lain", "Cek Status", "Selesai"]

    def _state_cek_status(self, text, intent):
        if "kembali" in text.lower() or "menu" in text.lower() or intent == "RESET":
            self._reset_all()
            return

        kode = text.strip().upper()
        reg  = self.registrations.get(kode)

        if reg:
            ev = reg['event']
            harga = "GRATIS" if ev['price'] == 0 else f"Rp {ev['price']:,}"
            self.response = (
                "✅ **Status Pendaftaran Ditemukan!**\n\n"
                f"📌 **Kode:** `{reg['code']}`\n"
                f"🟢 **Status:** {reg['status']}\n\n"
                f"👤 **Nama:** {reg['name']}\n"
                f"📧 **Email:** {reg['email']}\n"
                f"📱 **HP:** {reg['phone']}\n\n"
                f"🎪 **{ev['emoji']} {ev['title']}**\n"
                f"📅 {ev['date']} | 🕐 {ev['time']}\n"
                f"📍 {ev['location']}\n"
                f"💰 {harga}\n\n"
                f"🕒 **Waktu Daftar:** {reg['time']}"
            )
            self.state         = State.IDLE
            self.quick_replies = ["Lihat Event", "Batal Pendaftaran", "Selesai"]
        else:
            self.response = (
                f"❌ Kode registrasi **\"{kode}\"** tidak ditemukan.\n\n"
                "Pastikan kode Anda benar (format: `EVT-XXXXX`).\n"
                "Coba lagi atau ketik **'kembali'** untuk ke menu."
            )
            self.quick_replies = ["Kembali ke Menu"]

    def _state_cancelling(self, text, intent):
        if "kembali" in text.lower() or "menu" in text.lower() or intent == "RESET":
            self._reset_all()
            return

        kode = text.strip().upper()
        reg  = self.registrations.get(kode)

        if reg:
            self._cancel_code = kode
            self.state        = State.CANCEL_CONFIRM
            ev = reg['event']
            self.response = (
                f"⚠️ Anda akan membatalkan pendaftaran:\n\n"
                f"📌 **Kode:** `{reg['code']}`\n"
                f"👤 **Nama:** {reg['name']}\n"
                f"🎪 **{ev['emoji']} {ev['title']}**\n"
                f"📅 {ev['date']}\n\n"
                "Apakah Anda **yakin** ingin membatalkan?\n"
                "Ketik **YA** untuk konfirmasi pembatalan."
            )
            self.quick_replies = ["Ya, Batalkan", "Tidak, Kembali"]
        else:
            self.response = (
                f"❌ Kode **\"{kode}\"** tidak ditemukan.\n"
                "Periksa kembali kode Anda atau ketik **'kembali'**."
            )
            self.quick_replies = ["Kembali ke Menu"]

    def _state_cancel_confirm(self, text, intent):
        if intent == "YES":
            kode = self._cancel_code
            reg  = self.registrations.get(kode)
            if reg:
                ev = reg['event']
                # Kembalikan satu kuota
                ev['registered'] = max(0, ev['registered'] - 1)
                reg['status']    = "DIBATALKAN"
                del self.registrations[kode]
                self.response = (
                    "✅ **Pendaftaran Berhasil Dibatalkan**\n\n"
                    f"📌 Kode: `{kode}`\n"
                    f"👤 {reg['name']} — {ev['title']}\n\n"
                    "Kuota event sudah dikembalikan.\n"
                    "Anda bisa mendaftar ke event lain kapan saja 😊"
                )
                self.quick_replies = ["Lihat Event", "Selesai"]
            self.state       = State.IDLE
            self._cancel_code = None
        else:
            self.state        = State.IDLE
            self._cancel_code = None
            self.response     = "Pembatalan dibatalkan 😊 Pendaftaran Anda masih **aktif**."
            self.quick_replies = ["Lihat Event", "Cek Status"]

    # ─────────────────────────────────────────────
    # HELPER
    # ─────────────────────────────────────────────
    def _reset_all(self):
        """Reset FSM ke kondisi awal, bersihkan data sementara."""
        self.state          = State.IDLE
        self.selected_event = None
        self.user_info      = {}
        self._cancel_code   = None
        # Catatan: self.registrations TIDAK dikosongkan agar data tetap ada
        self.response = (
            "🔄 Sistem di-reset.\n\n"
            "👋 Selamat datang kembali di **EventBot**!\n"
            "Ketik **'lihat event'** untuk mulai."
        )
        self.quick_replies = ["Lihat Event", "Cek Status"]