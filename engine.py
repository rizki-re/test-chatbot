import re

class NLPEngine:
    def __init__(self):
        # DATA KATEGORI TIKET (Menggunakan huruf kecil sebagai KEY)
        self.menu_data = {
            "vip": {"price": 1500000, "emoji": "👑", "desc": "Tiket VIP, baris paling depan, Akses Free Merchandise & Lounge"},
            "festival": {"price": 850000, "emoji": "🎸", "desc": "Tiket Festival (Berdiri), area lapangan dekat panggung utama"},
            "reguler": {"price": 500000, "emoji": "🎟️", "desc": "Tiket Reguler (Duduk), area tribun tengah dengan nomor kursi"},
            "tribun": {"price": 350000, "emoji": "🏟️", "desc": "Tiket Tribun Atas (Duduk), area paling atas pemandangan luas"}
        }
        
        # Regex Setup Pemisah Kalimat & Fitur Pengurangan Item
        self.re_split = r',|\bdan\b|\bserta\b'
        self.re_reduce = r'(kurang|hapus|batal|cancel|remove)\s*(\d+)?\s*([a-zA-Z_]+)'
        
    def _parse_single_segment(self, text):
        """Memproses kategori tiket dan kuantitas di dalam satu segmen kalimat"""
        text = text.lower().strip()
        
        # Ambil angka jumlah tiket (jika tidak menulis angka, otomatis dianggap 1 tiket)
        qty_match = re.search(r'\d+', text)
        qty = int(qty_match.group()) if qty_match else 1
        
        # Cek kecocokan kata kunci kategori tiket di dalam teks input
        for item_key in self.menu_data.keys():
            if item_key in text: 
                return {
                    "item": item_key,
                    "qty": qty,
                    "price": self.menu_data[item_key]['price'],
                    "emoji": self.menu_data[item_key]['emoji']
                }
        return None

    def parse_orders(self, full_text):
        """Memecah kalimat majemuk menjadi daftar pesanan tiket"""
        segments = re.split(self.re_split, full_text.lower())
        found_orders = []
        for segment in segments:
            if segment.strip():
                order = self._parse_single_segment(segment)
                if order:
                    found_orders.append(order)
        return found_orders

    def detect_intent(self, text):
        """Mendeteksi maksud pengguna untuk kontrol status FSM"""
        text = text.lower()
        if re.search(r"(reset|ulang|batal semua|clear)", text):
            return "RESET"
        if re.search(r"(menu|daftar|kategori|pilihan|list|tiket apa saja)", text):
            return "ASK_MENU"
        if re.search(r"(bayar|selesai|checkout|cukup|pesan sekarang)", text):
            return "CHECKOUT"
        if re.search(r"(ya|yes|oke|betul|siap|lanjut|confirm)", text):
            return "YES"
        if re.search(r"(tidak|nggak|batal|nanti dulu)", text):
            return "NO"
        if re.search(self.re_reduce, text):
            return "REDUCE_ITEM"
        
        return "UNKNOWN"