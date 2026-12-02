import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE_DIR = Path("/home/wh4mi/Dokumen/S5/senin/pw/mbengkelQ")
IMG_DIR = BASE_DIR / "docs" / "final-testing" / "code_screenshots"
IMG_DIR.mkdir(parents=True, exist_ok=True)

OUT_DOCS = BASE_DIR / "docs" / "LAPORAN_PROYEK_MBENGKELQQ_SESUAI_TEMPLATE.docx"
OUT_PW = Path("/home/wh4mi/Dokumen/S5/senin/pw/LAPORAN PROYEK MB-engkelQQ (Sesuai Template).docx")


def get_mono_font(size=15):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
        "/usr/share/fonts/truetype/ubuntu/UbuntuMono-R.ttf",
    ]
    for c in candidates:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def get_sans_font(size=14):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for c in candidates:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def render_code_screenshot(filename: str, title: str, code_text: str) -> Path:
    lines = code_text.strip("\n").split("\n")
    font_code = get_mono_font(15)
    font_title = get_sans_font(14)

    padding_x = 24
    header_h = 40
    line_h = 22
    max_len = max(len(l) for l in lines) if lines else 40
    width = max(860, min(1250, padding_x * 2 + max_len * 9 + 60))
    height = header_h + padding_x + len(lines) * line_h + 24

    img = Image.new("RGB", (width, height), (22, 27, 34))
    draw = ImageDraw.Draw(img)

    # Window header bar
    draw.rectangle([(0, 0), (width, header_h)], fill=(33, 38, 45))
    draw.line([(0, header_h), (width, header_h)], fill=(48, 54, 61), width=1)

    # Traffic light dots
    draw.ellipse([(16, 13), (28, 25)], fill=(255, 95, 86))
    draw.ellipse([(36, 13), (48, 25)], fill=(255, 189, 46))
    draw.ellipse([(56, 13), (68, 25)], fill=(39, 201, 63))

    draw.text((84, 12), title, font=font_title, fill=(201, 209, 217))

    # Code lines with line numbers
    y = header_h + 16
    for idx, line in enumerate(lines, start=1):
        num_str = f"{idx:2d}"
        draw.text((18, y), num_str, font=font_code, fill=(110, 118, 129))
        color = (230, 237, 243)
        stripped = line.lstrip()
        if stripped.startswith("//") or stripped.startswith("/*") or stripped.startswith("*"):
            color = (139, 148, 158)
        elif "public function" in line or "return " in stripped or "if (" in stripped or "throw " in stripped:
            color = (121, 192, 255)
        draw.text((54, y), line, font=font_code, fill=color)
        y += line_h

    out_path = IMG_DIR / filename
    img.save(out_path, "PNG")
    return out_path


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.bold = True
    if level == 1:
        run.font.size = Pt(14)
        run.font.color.rgb = RGBColor(15, 44, 89)
    else:
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(30, 64, 120)
    return p


def add_body(doc, text, bold_prefix=None, space_after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.25
    if bold_prefix:
        r0 = p.add_run(bold_prefix)
        r0.bold = True
        r0.font.size = Pt(11)
    r = p.add_run(text)
    r.font.size = Pt(11)
    return p


def add_bullet(doc, text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.2
    if bold_prefix:
        r0 = p.add_run(bold_prefix)
        r0.bold = True
        r0.font.size = Pt(11)
    r = p.add_run(text)
    r.font.size = Pt(11)
    return p


def style_table(table, col_widths, headers, rows):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    hdr_cells = table.rows[0].cells
    for idx, h in enumerate(headers):
        hdr_cells[idx].width = Inches(col_widths[idx])
        set_cell_shading(hdr_cells[idx], "0F2C59")
        set_cell_margins(hdr_cells[idx], top=110, bottom=110, left=120, right=120)
        p = hdr_cells[idx].paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(255, 255, 255)

    for r_idx, row_data in enumerate(rows):
        row_cells = table.add_row().cells
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            row_cells[c_idx].width = Inches(col_widths[c_idx])
            set_cell_shading(row_cells[c_idx], bg)
            set_cell_margins(row_cells[c_idx], top=80, bottom=80, left=120, right=120)
            p = row_cells[c_idx].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.size = Pt(10)
            if c_idx == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def main():
    # 1. Render 4 actual code screenshots
    img1 = render_code_screenshot(
        "code_1_booking_list.png",
        "app/Http/Controllers/BookingController.php & app/Services/BookingService.php",
        """public function index(): View
{
    $this->authorize('viewAny', Booking::class);
    $bookings = $this->bookingService->listFor(auth()->user());
    return view('bookings.index', compact('bookings'));
}

// BookingService::listFor() — Relasi bookings -> users (customer_id) & vehicles (vehicle_id)
public function listFor(User $user, int $perPage = 15)
{
    return $user->isAdmin()
        ? Booking::with(['customer', 'vehicle'])->latest()->paginate($perPage)
        : Booking::forCustomer($user->id)->with('vehicle')->latest()->paginate($perPage);
}"""
    )

    img2 = render_code_screenshot(
        "code_2_service_order_items.png",
        "app/Services/ServiceOrderService.php — addItem() (Price Snapshot & Stok Atomik)",
        """// Relasi service_order_items -> service_orders (service_order_id) & service_items (service_item_id)
$orderItem = ServiceOrderItem::create([
    'service_order_id'   => $lockedOrder->id,
    'service_item_id'    => $serviceItemId,
    'item_name_snapshot' => $item->name,   // price snapshot agar histori aman
    'price_snapshot'     => $item->price,
    'quantity'           => $quantity,
    'subtotal'           => $subtotal,
]);

if ($item->is_sparepart && $item->stock !== null) {
    $item->decrement('stock', $quantity);
}
$lockedOrder->recalculate();"""
    )

    img3 = render_code_screenshot(
        "code_3_payment_verify.png",
        "app/Services/PaymentService.php — verify() (Atomic Row Lock & Relasi Booking)",
        """// Relasi payments -> service_orders (service_order_id) & users (verified_by)
public function verify(Payment $payment, int $adminId): Payment
{
    return DB::transaction(function () use ($payment, $adminId) {
        $lockedPayment = Payment::where('id', $payment->id)->lockForUpdate()->firstOrFail();

        if ($lockedPayment->status !== 'waiting_verification') {
            throw new \\RuntimeException("Status tidak valid untuk verifikasi.");
        }

        $lockedPayment->update([
            'status'      => 'verified',
            'verified_by' => $adminId,
            'verified_at' => now(),
            'paid_at'     => now(),
        ]);
        // Sinkronisasi status booking -> paid / ready_for_delivery / completed"""
    )

    img4 = render_code_screenshot(
        "code_4_invoice_report.png",
        "app/Http/Controllers/InvoiceController.php — Laporan / Invoice Hasil Servis",
        """// Relasi lengkap: ServiceOrder -> Booking -> Customer & Vehicle, Mechanic, Items, Payments
public function show(ServiceOrder $serviceOrder): View
{
    $this->authorize('view', $serviceOrder);

    $serviceOrder->load([
        'booking.customer',
        'booking.vehicle',
        'booking.deliveryTasks',
        'mechanic',
        'items',
        'payments',
    ]);

    return view('invoices.show', compact('serviceOrder'));
}"""
    )

    # 2. Build Document
    doc = docx.Document()
    for sec in doc.sections:
        sec.top_margin = Inches(1.0)
        sec.bottom_margin = Inches(1.0)
        sec.left_margin = Inches(1.0)
        sec.right_margin = Inches(1.0)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(11)

    # ==================== COVER PAGE ====================
    p_cov1 = doc.add_paragraph()
    p_cov1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cov1.paragraph_format.space_before = Pt(36)
    r = p_cov1.add_run("LAPORAN PROYEK APLIKASI WEB\n")
    r.bold = True
    r.font.size = Pt(20)
    r.font.color.rgb = RGBColor(15, 44, 89)

    p_cov2 = doc.add_paragraph()
    p_cov2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cov2.paragraph_format.space_after = Pt(24)
    r = p_cov2.add_run("MATA KULIAH PEMROGRAMAN WEB")
    r.bold = True
    r.font.size = Pt(14)

    p_cov3 = doc.add_paragraph()
    p_cov3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cov3.paragraph_format.space_before = Pt(18)
    p_cov3.paragraph_format.space_after = Pt(36)
    r = p_cov3.add_run("MotoCare (MB-engkelQQ)\nSistem Informasi Manajemen Servis &\nMedical Checkup Kendaraan Motor Berbasis Web")
    r.bold = True
    r.font.size = Pt(15)
    r.font.color.rgb = RGBColor(30, 64, 120)

    p_tim = doc.add_paragraph()
    p_tim.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tim.paragraph_format.space_after = Pt(8)
    r = p_tim.add_run("Anggota TIM:")
    r.bold = True
    r.font.size = Pt(12)

    members = [
        "1. Ridho Ramadani E. (2401020121)",
        "2. Muhammad Agus Farhan Talib (2401020111)",
        "3. Firman Dwi Syahputra (2401020112)",
        "4. Farrel Abhista Farouk (2401020117)",
        "5. Saif Alif Abyan (2401020163)",
    ]
    for m in members:
        pm = doc.add_paragraph()
        pm.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pm.paragraph_format.space_after = Pt(3)
        rm = pm.add_run(m)
        rm.font.size = Pt(11)

    p_foot = doc.add_paragraph()
    p_foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_foot.paragraph_format.space_before = Pt(60)
    rf = p_foot.add_run("SEMESTER GANJIL\nTAHUN AKADEMIK 2026/2027\nPROGRAM STUDI TEKNIK INFORMATIKA")
    rf.bold = True
    rf.font.size = Pt(12)

    doc.add_page_break()

    # ==================== DAFTAR ISI ====================
    add_heading(doc, "DAFTAR ISI", level=1)
    toc_items = [
        "1. LATAR BELAKANG",
        "2. IDE PENYELESAIAN",
        "3. DESKRIPSI TUGAS ANGGOTA KELOMPOK",
        "4. IMPLEMENTASI RELASI TABEL (KOLOM – KOLOM TABEL)",
        "5. KODE PROGRAM",
        "6. HASIL PENGUJIAN FITUR",
        "7. HASIL PENGUJIAN PERFORMA",
        "8. KESIMPULAN",
    ]
    for item in toc_items:
        add_body(doc, item, space_after=4)

    doc.add_page_break()

    # ==================== 1. LATAR BELAKANG ====================
    add_heading(doc, "1. LATAR BELAKANG", level=1)
    add_body(
        doc,
        "Pengelolaan layanan bengkel kendaraan bermotor di era modern sering menghadapi berbagai kendala operasional apabila masih dilakukan secara manual, seperti pencatatan antrean servis di buku fisik, ketidakjelasan estimasi waktu pengerjaan, kurang transparannya rincian biaya jasa dan suku cadang (sparepart), serta kesulitan dalam melacak riwayat kondisi kendaraan pelanggan."
    )
    add_body(
        doc,
        "Selain itu, banyak pelanggan memiliki keterbatasan waktu untuk datang langsung ke bengkel sehingga membutuhkan layanan penjemputan dan pengantaran kendaraan (pickup & delivery), serta pembayaran digital yang terdokumentasi dengan rapi. Oleh karena itu, dibutuhkan sebuah sistem informasi berbasis web yang terintegrasi untuk menghubungkan Customer, Mekanik, Kurir, dan Admin bengkel secara real-time, aman, dan akuntabel."
    )

    # ==================== 2. IDE PENYELESAIAN ====================
    add_heading(doc, "2. IDE PENYELESAIAN", level=1)
    add_body(
        doc,
        "Untuk menjawab permasalahan tersebut, tim kami membangun aplikasi web MotoCare (MB-engkelQQ) menggunakan framework Laravel 11, Tailwind CSS, Alpine.js, dan database relasional MySQL (dengan dukungan REST API v1 Laravel Sanctum)."
    )
    add_body(doc, "Solusi utama yang diimplementasikan meliputi:")
    add_bullet(doc, "Customer dapat mendaftarkan kendaraan pribadi, memesan jadwal servis (booking), memilih opsi antar-jemput, memantau progres diagnosis mekanik, melihat invoice, dan mengunggah bukti pembayaran.", "Portal Pelanggan (Customer): ")
    add_bullet(doc, "Admin mengonfirmasi booking dengan mekanisme auto-assignment mekanik berdasarkan spesialisasi mesin (2 Tak, 4 Tak, Kelistrikan) dan beban kerja terendah.", "Auto-Assignment Mekanik: ")
    add_bullet(doc, "Mekanik mencatat diagnosis kerusakan ('Medical Checkup' kendaraan) dan menambahkan jasa/sparepart yang otomatis memotong stok dan mengunci snapshot harga transaksi.", "Diagnosis & Price Snapshot: ")
    add_bullet(doc, "Kurir menerima tugas penjemputan dan pengantaran dengan perhitungan tarif otomatis berbasis jarak.", "Manajemen Pickup & Delivery: ")
    add_bullet(doc, "Setiap peran dibatasi dengan Role-Based Access Control (RBAC), anti-IDOR policy, pessimistic row locking untuk verifikasi pembayaran, dan pencatatan Audit Log.", "Keamanan & Integritas Data: ")

    # ==================== 3. DESKRIPSI TUGAS ANGGOTA KELOMPOK ====================
    add_heading(doc, "3. DESKRIPSI TUGAS ANGGOTA KELOMPOK", level=1)
    tbl_members = doc.add_table(rows=1, cols=3)
    style_table(
        tbl_members,
        [0.5, 2.2, 3.8],
        ["No.", "Nama Anggota", "Deskripsi Pekerjaan"],
        [
            ["1", "Ridho Ramadani E.\n(2401020121)", "Perancangan arsitektur backend, skema database 15 tabel & relasi Eloquent, service layer (MechanicAssignment, Payment, DeliveryTask), audit keamanan, serta validasi API & performa."],
            ["2", "Muhammad Agus Farhan Talib\n(2401020111)", "Integrasi frontend Blade dengan controller, alur form booking, kendaraan & upload pembayaran, QA/QC fungsional frontend, serta persiapan skenario demo presentasi."],
            ["3", "Firman Dwi Syahputra\n(2401020112)", "Perancangan UI/UX responsif menggunakan Tailwind CSS, implementasi dashboard 4 role (Customer, Mekanik, Kurir, Admin), serta penyusunan materi visual slide presentasi."],
            ["4", "Farrel Abhista Farouk\n(2401020117)", "Perancangan Sequence Diagram, integrasi alur bisnis end-to-end antar modul, penyusunan EndToEndBusinessFlowTest, dan pengujian kontrak 45 endpoint REST API."],
            ["5", "Saif Alif Abyan\n(2401020163)", "Perancangan Use Case Diagram, koordinasi QA/QC (354 automated tests PHPUnit), bug tracking & retest, serta eksekusi 6 skenario performance testing menggunakan Grafana k6."],
        ]
    )

    # ==================== 4. IMPLEMENTASI RELASI TABEL ====================
    add_heading(doc, "4. IMPLEMENTASI RELASI TABEL (KOLOM – KOLOM TABEL)", level=1)
    add_body(doc, "Berikut daftar relasi utama yang diimplementasikan pada database motocare:")

    relations = [
        ("Tabel vehicles (user_id) → Tabel users (id)", "Kolom user_id pada tabel vehicles mengidentifikasi pemilik kendaraan dari tabel users (role customer) dengan aturan cascadeOnDelete."),
        ("Tabel bookings (customer_id) → Tabel users (id)", "Kolom customer_id pada tabel bookings mencatat customer pemesan layanan servis dari tabel users."),
        ("Tabel bookings (vehicle_id) → Tabel vehicles (id)", "Kolom vehicle_id pada tabel bookings menghubungkan pesanan servis dengan unit motor spesifik milik customer pada tabel vehicles."),
        ("Tabel service_orders (booking_id) → Tabel bookings (id)", "Kolom booking_id pada tabel service_orders merepresentasikan hubungan 1-to-1 antara booking yang dikonfirmasi dengan perintah kerja bengkel."),
        ("Tabel service_orders (mechanic_id) → Tabel users (id)", "Kolom mechanic_id pada tabel service_orders menunjuk mekanik penanggung jawab pengerjaan servis dari tabel users (role mechanic)."),
        ("Tabel service_order_items (service_order_id) → Tabel service_orders (id)", "Kolom service_order_id menghubungkan setiap rincian item jasa atau sparepart ke order servis induknya."),
        ("Tabel service_order_items (service_item_id) → Tabel service_items (id)", "Kolom service_item_id mereferensikan katalog master jasa/sparepart pada tabel service_items sekaligus menyimpan price snapshot."),
        ("Tabel payments (service_order_id) → Tabel service_orders (id)", "Kolom service_order_id menghubungkan transaksi pembayaran dan bukti transfer dengan tagihan order servis."),
        ("Tabel payments (verified_by) → Tabel users (id)", "Kolom verified_by mencatat ID Admin yang melakukan verifikasi atau penolakan pembayaran."),
        ("Tabel delivery_tasks (booking_id) → Tabel bookings (id)", "Kolom booking_id menghubungkan tugas penjemputan (pickup) dan pengantaran (delivery) dengan data booking."),
        ("Tabel delivery_tasks (courier_id) → Tabel users (id)", "Kolom courier_id menunjuk kurir dari tabel users (role courier) yang bertugas menjemput/mengantar kendaraan."),
        ("Tabel notifications (user_id) → Tabel users (id) & audit_logs (user_id) → Tabel users (id)", "Menghubungkan notifikasi sistem dan jejak audit aktivitas keamanan ke masing-masing aktor pengguna."),
    ]
    for rel_title, rel_desc in relations:
        add_bullet(doc, "", rel_title)
        add_body(doc, rel_desc, space_after=5)

    # ==================== 5. KODE PROGRAM ====================
    add_heading(doc, "5. KODE PROGRAM", level=1)

    code_sections = [
        (
            "a. Relasi bookings (customer_id, vehicle_id) → Tabel users (id) & vehicles (id)",
            "Kode program daftar/list booking sesuai hak akses role",
            img1,
            "Kode program ini digunakan untuk menampilkan daftar booking milik customer atau seluruh booking untuk admin dengan eager-loading relasi customer dan vehicle."
        ),
        (
            "b. Relasi service_order_items (service_order_id, service_item_id) → Tabel service_orders & service_items",
            "Kode program penambahan item jasa/sparepart, price snapshot, dan pengurangan stok",
            img2,
            "Kode program ini digunakan oleh mekanik untuk menambahkan jasa atau sparepart ke service order, mengunci harga snapshot dari master database, mengurangi stok sparepart secara atomik, dan menghitung ulang grand total."
        ),
        (
            "c. Relasi payments (service_order_id, verified_by) → Tabel service_orders & users",
            "Kode program verifikasi pembayaran oleh Admin",
            img3,
            "Kode program ini digunakan Admin untuk memverifikasi bukti pembayaran menggunakan database transaction dan lockForUpdate() guna mencegah verifikasi ganda, mencatat admin verifikator, serta memperbarui status booking."
        ),
        (
            "d. Relasi lengkap ServiceOrder → Booking, Customer, Vehicle, Mechanic, Items, Payments",
            "Kode program laporan hasil servis dan invoice",
            img4,
            "Kode program ini digunakan untuk menampilkan laporan akhir servis dan invoice terpadu yang menggabungkan data pelanggan, kendaraan, diagnosis mekanik, rincian biaya item, ongkos antar-jemput, dan status pembayaran."
        ),
    ]

    for rel_hdr, sub_title, img_path, desc in code_sections:
        add_heading(doc, rel_hdr, level=2)
        add_body(doc, sub_title, bold_prefix="Fungsi: ", space_after=4)
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_after = Pt(4)
        p_img.add_run().add_picture(str(img_path), width=Inches(6.2))
        add_body(doc, desc, space_after=8)

    # ==================== 6. HASIL PENGUJIAN FITUR ====================
    add_heading(doc, "6. HASIL PENGUJIAN FITUR", level=1)
    add_body(
        doc,
        "Pengujian fungsional seluruh use case pada 4 role telah dijalankan melalui PHPUnit Automated Feature Test Suite (354 passed, 939 assertions, 0 failed) serta uji smoke test HTTP."
    )

    tbl_features = doc.add_table(rows=1, cols=4)
    style_table(
        tbl_features,
        [0.45, 3.35, 1.5, 1.2],
        ["No", "Nama Fitur (Use Case)", "Aktor", "Berjalan?"],
        [
            ["1", "Registrasi, Login, Logout, Edit & Hapus Profil", "Guest / Semua Role", "Ya (PASS)"],
            ["2", "CRUD Kendaraan (Tambah, Edit, Hapus, & Re-add Plat Sama)", "Customer", "Ya (PASS)"],
            ["3", "Buat Booking Servis (Reguler & Pickup) & Batalkan Booking", "Customer", "Ya (PASS)"],
            ["4", "Pantau Service Order, Lihat Invoice, & Upload Bukti Bayar", "Customer", "Ya (PASS)"],
            ["5", "Ajukan Ulang Pembayaran Setelah Ditolak", "Customer", "Ya (PASS)"],
            ["6", "Mulai Servis, Input Diagnosis, Tambah Sparepart/Jasa, & Selesai", "Mechanic", "Ya (PASS)"],
            ["7", "Lihat Katalog Jasa & Sparepart Aktif (Read-Only)", "Mechanic", "Ya (PASS)"],
            ["8", "Lihat Tugas Jemput/Antar, Mulai & Selesaikan Pengantaran", "Courier", "Ya (PASS)"],
            ["9", "Konfirmasi Booking, Auto-Assign Mekanik, & Tandai Motor Tiba", "Admin", "Ya (PASS)"],
            ["10", "Assign Kurir ke Tugas Pickup/Delivery & Atur Tarif per Km", "Admin", "Ya (PASS)"],
            ["11", "Verifikasi / Tolak Pembayaran & Atur Rekening Bank / QRIS", "Admin", "Ya (PASS)"],
            ["12", "Kelola Data Customer, Mekanik, Kurir (Toggle Aktif), & Master Item", "Admin", "Ya (PASS)"],
        ]
    )

    # ==================== 7. HASIL PENGUJIAN PERFORMA ====================
    add_heading(doc, "7. HASIL PENGUJIAN PERFORMA", level=1)
    add_heading(doc, "a. Spesifikasi Komputer Server yang Diuji", level=2)
    add_bullet(doc, "Intel(R) Core(TM) i7-8665U CPU @ 1.90GHz (8 CPUs)", "Processor: ")
    add_bullet(doc, "15 GiB RAM", "Memori (RAM): ")
    add_bullet(doc, "Linux (64-bit), PHP 8.4 (CLI Server, PHP_CLI_SERVER_WORKERS=4), Laravel 11.56.1", "Sistem & Runtime: ")
    add_bullet(doc, "Grafana k6 v0.54.0 (linux/amd64) pada Base URL http://127.0.0.1:8000", "Tool Pengujian: ")

    add_heading(doc, "b. Jumlah Virtual User Berhasil dan Gagal (Hasil Aktual k6)", level=2)
    add_body(
        doc,
        "Pengujian dilakukan pada 6 skenario beban (Smoke, Load, Stress, Spike, Soak, dan Breakpoint) dengan total 9.958 HTTP request. Seluruh virtual user berhasil menyelesaikan transaksi dengan error rate 0,00% (0 gagal)."
    )

    tbl_k6 = doc.add_table(rows=1, cols=7)
    style_table(
        tbl_k6,
        [0.45, 1.35, 0.8, 0.9, 0.9, 1.05, 1.05],
        ["No", "Skenario Uji", "VU Target", "VU Berhasil", "VU Gagal", "p95 Latency", "Status"],
        [
            ["1", "Smoke Test", "2 VU", "2 VU (140 req)", "0 (0.00%)", "82.26 ms", "PASS"],
            ["2", "Load Test", "10 VU", "10 VU (1.070 req)", "0 (0.00%)", "306.04 ms", "PASS"],
            ["3", "Stress Test", "25 VU", "25 VU (2.244 req)", "0 (0.00%)", "525.93 ms", "PASS"],
            ["4", "Spike Test", "25 VU", "25 VU (1.458 req)", "0 (0.00%)", "305.13 ms", "PASS"],
            ["5", "Soak Test", "6 VU", "6 VU (1.623 req)", "0 (0.00%)", "104.84 ms", "PASS"],
            ["6", "Breakpoint Test", "45 VU", "45 VU (3.423 req)", "0 (0.00%)", "505.56 ms", "PASS"],
        ]
    )

    add_heading(doc, "c. Estimasi Spesifikasi Sesuai Kelipatan Jumlah User", level=2)
    add_body(
        doc,
        "Berdasarkan hasil benchmark k6 (puncak lokal 45 VU mencapai 56,61 req/s dengan PHP CLI 4 worker tanpa error), berikut estimasi kebutuhan spesifikasi server untuk skala produksi (menggunakan Nginx + PHP-FPM):"
    )
    tbl_est = doc.add_table(rows=1, cols=4)
    style_table(
        tbl_est,
        [1.4, 1.5, 1.6, 2.0],
        ["Kelipatan Beban User", "Estimasi Throughput", "Spesifikasi Server Minimal", "Konfigurasi Disarankan"],
        [
            ["1x – 50 VU (Skala 1 Bengkel)", "~55 – 60 req/s", "2 vCPU, 2 GB RAM, SSD 20 GB", "Nginx + PHP-FPM (pm.max_children=20), MySQL 8"],
            ["2x – 100 VU (Cabang Menengah)", "~110 – 120 req/s", "4 vCPU, 4 GB RAM, SSD 40 GB", "Nginx + PHP-FPM (pm.max_children=40), Redis Cache"],
            ["5x – 250+ VU (Multi-Cabang)", "~280+ req/s", "8 vCPU, 8–16 GB RAM, NVMe", "Laravel Octane (FrankenPHP/Swoole) + Load Balancer + Read Replica"],
        ]
    )

    # ==================== 8. KESIMPULAN ====================
    add_heading(doc, "8. KESIMPULAN", level=1)
    add_body(
        doc,
        "Pada project ini kami menggunakan database dengan nama motocare dengan jumlah tabel 15 tabel. Pada database ini terdapat 13 relasi foreign key yang digunakan agar aplikasi yang kami buat dapat berjalan sesuai dengan rencana proyek yang kami susun."
    )
    add_body(
        doc,
        "Seluruh fitur utama untuk 4 peran aktor (Customer, Mekanik, Kurir, dan Admin) telah teruji berjalan baik dengan hasil 354 automated tests lulus (0 failed) dan pengujian performa Grafana k6 mencapai 100% checks passed (0% error rate hingga 45 Virtual Users simultan). Dengan demikian, sistem web MotoCare (MB-engkelQQ) dinyatakan layak untuk didemonstrasikan pada presentasi akhir dan siap dideploy ke server produksi."
    )

    doc.save(OUT_DOCS)
    doc.save(OUT_PW)
    print(f"Saved: {OUT_DOCS}")
    print(f"Saved: {OUT_PW}")


if __name__ == "__main__":
    main()

