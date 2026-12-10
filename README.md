# Bookspace

A peer-to-peer book-lending platform for students.

Bookspace merupakan platform sosial bagi mahasiswa untuk terhubung dengan sesama pecinta buku, berbagi pengalaman membaca, dan saling mengakses koleksi buku. Pengguna dapat menemukan serta menambahkan teman, berkomunikasi melalui direct message (DM), menawarkan dan meminjam buku, hingga memberikan ulasan. Selain itu, Bookspace menyediakan fitur pencatatan riwayat membaca yang memungkinkan pengguna melihat buku-buku yang telah diselesaikan dan memperoleh badge sebagai bentuk apresiasi atas aktivitas membaca mereka.

Mata kuliah: Dasar-Dasar Pemrograman 1 (DDP-1
Kelas: D
Semester: 1 (satu)
Kelompok: 12

  Informasi       Tautan
  --------------- -------------------------------------------
  Repository      https://github.com/eipkawai/bookspace
  Demo aplikasi   https://v47ws0kv-5000.asse.devtunnels.ms/

> Catatan: tautan demo menggunakan Developer Tunnel. Aplikasi hanya
> dapat diakses ketika server dan tunnel masih aktif.

# Daftar Isi

1.  [Latar Belakang]
2.  [Validasi Ide melalui Survei]
3.  [Solusi dan Keunikan]
4.  [Fitur Aplikasi]
5.  [Materi DDP-1 dan Penerapannya]
6.  [Teknologi di Luar Materi Kelas]
7.  [Arsitektur dan Struktur Proyek]
8.  [Instalasi dan Cara Menjalankan]
9.  [Alur Penggunaan]
10. [Validasi, Error Handling, dan
    Keamanan]
11. [Pembagian Tugas]
12. [Alur Kerja Git]
13. [Video Presentasi]
14. [Keterbatasan dan Pengembangan]

------------------------------------------------------------------------

1. Latar Belakang
Ide Bookspace berawal dari percakapan di media sosial mengenai
keberadaan komunitas membaca atau komunitas bibliophile. Sebuah
unggahan menanyakan apakah terdapat komunitas untuk orang-orang yang
gemar membaca dan memperoleh tanggapan dari pengguna lain yang
menunjukkan ketertarikan untuk bergabung.

Dari percakapan tersebut, muncul gagasan untuk menghadirkan ruang
digital yang dapat menghubungkan orang-orang dengan minat membaca yang
sama sekaligus membantu mereka berbagi akses terhadap buku. Gagasan ini
kemudian dikembangkan menjadi Bookspace, sebuah platform peminjaman dan
penyewaan buku antarmahasiswa.

Mahasiswa terkadang membutuhkan buku referensi hanya untuk jangka waktu
tertentu, misalnya selama satu semester atau ketika mengerjakan tugas.
Membeli buku baru tidak selalu efisien, sedangkan ketersediaan buku di
perpustakaan maupun informasi mengenai orang yang memilikinya belum
tentu mudah diketahui.

Di sisi lain, mahasiswa mungkin memiliki buku yang sudah jarang
digunakan dan dapat dimanfaatkan orang lain. Peminjaman antarindividu
dapat terkendala oleh kurangnya informasi ketersediaan, kekhawatiran
terhadap kondisi buku, serta kepercayaan mengenai pengembalian buku.

Bookspace ditujukan terutama bagi mahasiswa di lingkungan
Indonesia, khususnya mahasiswa yang membutuhkan buku untuk jangka waktu tertentu atau memiliki buku yang bersedia dipinjamkan.

------------------------------------------------------------------------

2. Validasi Ide melalui Survei

Untuk memvalidasi permasalahan dan kebutuhan calon pengguna, kelompok
melakukan survei terhadap 31 responden di lingkungan Fasilkom UI.

# Temuan Utama

  -----------------------------------------------------------------------
  Aspek                                                             Hasil
  ------------------------------ ----------------------------------------
  Pernah kesulitan mencari atau          96,8% (30 dari 31 responden)
  meminjam buku                  

  Kesulitan mengetahui                                              58,1%
  ketersediaan buku              

  Tidak mengetahui siapa yang                                       48,4%
  menyediakan buku               

  Khawatir kondisi buku tidak                                       67,7%
  sesuai deskripsi               

  Kurang percaya terhadap                                           67,7%
  pengguna lain                  

  Khawatir buku tidak                                               64,5%
  dikembalikan                   

  Menganggap rating dan review                                      77,4%
  penting/sangat penting         

  Tertarik menggunakan platform                                     80,6%
  peminjaman/penyewaan buku      

  Berpotensi besar menggunakan                                      74,2%
  Bookspace jika tersedia        
  -----------------------------------------------------------------------

# Fitur yang Paling Dibutuhkan

Berdasarkan pilihan responden (maksimal tiga pilihan per orang), lima
fitur dengan permintaan tertinggi adalah: 1. Rating dan review buku ---
71,0%. 2. Informasi detail dan ketersediaan buku --- 61,3%. 3.
Fitur menawarkan atau menyewakan buku --- 54,8%. 4. Fitur peminjaman
buku --- 48,4%. 5. Pencarian dan katalog buku --- 45,2%.

# Kesimpulan

Hasil survei menunjukkan bahwa kendala dalam mencari dan meminjam buku
dialami oleh hampir seluruh responden. Selain persoalan akses,
kepercayaan juga menjadi faktor penting dalam peminjaman antarindividu.
Karena itu, solusi yang dibutuhkan bukan hanya katalog buku, tetapi juga
informasi ketersediaan yang jelas dan sistem reputasi pengguna.

Bookspace dikembangkan untuk menjawab kebutuhan tersebut melalui katalog
terpusat, alur transaksi yang tercatat, komunikasi per transaksi, serta
fitur rating dan ulasan.

Sumber: Kesimpulan Survei BookSpace dan Pemetaan Rubrik Penilaian, N =
31 responden, sasaran lingkungan Fasilkom UI.

------------------------------------------------------------------------

3. Solusi dan Keunikan

Bookspace merupakan platform peminjaman dan penyewaan buku antarpengguna
(peer-to-peer book lending). Satu akun dapat digunakan sebagai pemilik
buku sekaligus peminjam.

  -----------------------------------------------------------------------
  Cara yang umum          Keterbatasan            Solusi Bookspace
  digunakan                                       
  ----------------------- ----------------------- -----------------------
  Grup percakapan atau    Informasi tersebar dan  Katalog, permintaan
  media sosial            riwayat kesepakatan     pinjam, dan riwayat
                          sulit ditelusuri        transaksi

  Perpustakaan            Koleksi dan jumlah      Buku dapat ditawarkan
                          salinan terbatas        oleh banyak pemilik

  Marketplace jual-beli   Pengguna harus membeli  Peminjaman atau
                          buku                    penyewaan untuk jangka
                                                  waktu tertentu
  -----------------------------------------------------------------------

# Keunikan

-   Satu akun, dua peran. Pengguna dapat menawarkan dan meminjam
    buku tanpa mengganti akun.
-   Informasi ketersediaan. Pengguna dapat melihat buku yang siap
    dipinjam maupun yang sedang dipinjam.
-   Harga mingguan terjangkau. Pemilik memilih tarif Gratis,
    Rp2.000, atau Rp5.000 per minggu.
-   Transaksi tercatat. Permintaan, persetujuan, status peminjaman,
    dan pengembalian dikelola melalui sistem.
-   Chat per transaksi. Komunikasi tersedia bagi pihak-pihak yang
    terlibat dalam transaksi terkait.
-   Bookmark membaca. Pengguna dapat menyimpan halaman terakhir yang
    dibaca.
-   Dua jenis ulasan. Ulasan buku dibedakan dari ulasan pengalaman
    transaksi antarpengguna.

------------------------------------------------------------------------

4. Fitur Aplikasi

  -----------------------------------------------------------------------
  Modul                   Fitur                   Status
  ----------------------- ----------------------- -----------------------
  Autentikasi             Registrasi, login,      Selesai
                          logout, dan session     

  Verifikasi              Verifikasi email dengan Selesai
                          kode 6 digit (simulasi) 

  Profil                  Melihat dan mengubah    Selesai
                          informasi profil        

  Kelola buku             Menambah, melihat,      Selesai
                          mengubah, dan menghapus 
                          buku                    

  Katalog                 Pencarian judul/penulis Selesai
                          dan filter              
                          kategori/ketersediaan   

  Detail buku             Informasi buku,         Selesai
                          pemilik, kondisi, dan   
                          harga                   

  Pengajuan pinjam        Memilih durasi 1--4     Selesai
                          minggu dan menghitung   
                          total harga             

  Permintaan masuk        Pemilik menyetujui atau Selesai
                          menolak permintaan      

  Permintaan saya         Melihat status dan      Selesai
                          mengelola permintaan    

  Serah terima dan        Konfirmasi serah terima Selesai
  pengembalian            dan pengembalian        

  Pembayaran              Simulasi pembayaran     Selesai
                          tanpa uang sungguhan    

  Perpanjangan            Mengajukan perpanjangan Selesai
                          durasi                  

  Riwayat transaksi       Melihat transaksi dan   Selesai
                          statusnya               

  Chat                    Percakapan antarpihak   Selesai
                          dalam satu transaksi    

  Bookmark membaca        Menyimpan halaman       Selesai
                          terakhir yang dibaca    

  Rating dan ulasan buku  Memberi penilaian       Selesai
                          terhadap buku           

  Ulasan transaksi        Menilai pihak lain      Selesai
                          setelah transaksi       
                          selesai                 

  Dashboard               Ringkasan aktivitas dan Selesai
                          informasi akun          
  -----------------------------------------------------------------------
  
------------------------------------------------------------------------

5. Materi DDP-1 dan Penerapannya

Proyek Bookspace dikembangkan dengan menggunakan dasar-dasar pemrograman
Python yang dipelajari sepanjang perkuliahan DDP-1. Materi tersebut
menjadi landasan untuk menyusun logika aplikasi, mengolah data, membuat
fungsi, dan mengatur alur program.

5.1 Dasar dan Logika Pemrograman (Slide 2--3)

Materi: variabel dan tipe data, sistem bilangan, percabangan `if/else`,
serta perulangan `for/while`.

Penerapan: - Variabel menyimpan data buku, pengguna, harga, dan status
transaksi. - Percabangan memeriksa kondisi login, kepemilikan buku,
ketersediaan, dan status transaksi. - Perulangan menampilkan daftar
buku, permintaan, pesan, dan data lain. - Operasi numerik digunakan
untuk menghitung durasi serta total biaya peminjaman.

5.2 Teks, File, Error, dan Fungsi (Slide 4--6.1)

Materi: string, file teks, exception handling (`try/except`), dan
fungsi.

Penerapan: - String mengolah judul, penulis, deskripsi buku, nama
pengguna, dan input formulir. - Fungsi memisahkan proses aplikasi
menjadi bagian yang lebih terstruktur dan dapat digunakan kembali. -
`try/except` menangani input yang tidak sesuai, misalnya ketika mengubah
input formulir menjadi bilangan. - File Python dan template HTML disusun
dalam struktur folder agar kode mudah dikelola.

5.3 Struktur Data dan Rekursi (Slide 6.2--8)

Materi: `list`, `tuple`, `set`, `dictionary`, dan rekursi.

Penerapan: - Struktur data digunakan untuk mengelola kumpulan
informasi. - Dictionary digunakan untuk mengakses data berdasarkan
atribut, misalnya informasi buku dan pengguna yang diteruskan ke
template. - List digunakan dalam pengolahan kumpulan data seperti daftar
buku dan pilihan kategori. - Tuple, set, dan rekursi merupakan bagian
dari cakupan pembelajaran; penggunaannya pada aplikasi disesuaikan
dengan kebutuhan implementasi.

5.4 OOP dan GUI (Slide 9--11)

Materi: class/object, inheritance, OOP lanjutan, dan antarmuka grafis
menggunakan Tkinter.

Penerapan dan kaitannya: - Konsep modularitas digunakan untuk memisahkan
tanggung jawab setiap bagian aplikasi. - Bookspace menggunakan antarmuka
berbasis web, bukan aplikasi desktop Tkinter. - Tampilan dibangun
menggunakan HTML, CSS, Bootstrap, dan template Jinja2.

5.5 Binary dan Topik Lanjutan (Slide 12--13+)

Materi: binary files, functional programming, iterator, `lambda`,
generator, dan random numbers.

Materi tersebut menjadi bagian dari cakupan pembelajaran DDP-1.
Penerapannya pada Bookspace disesuaikan dengan kebutuhan fitur; tidak
semua topik digunakan secara langsung sebagai komponen inti aplikasi.

------------------------------------------------------------------------

6. Teknologi di Luar Materi Kelas

Selain materi Python yang dipelajari di kelas, pengembangan Bookspace
memperkenalkan teknologi dan konsep baru untuk membangun aplikasi web
berbasis database.

  -----------------------------------------------------------------------
  Teknologi/konsep        Fungsi                  Lokasi penerapan
  ----------------------- ----------------------- -----------------------
  Flask               Menghubungkan URL       `app.py`, `routes/`
                          dengan fungsi Python    
                          dan menangani           
                          request/response        

  Flask Blueprint     Memisahkan route        `routes/`
                          berdasarkan modul fitur 

  Jinja2              Menggabungkan data      `templates/`
                          Python dengan template  
                          HTML, termasuk          
                          pewarisan, kondisi, dan 
                          perulangan              

  SQLite              Menyimpan data          `database/`
                          pengguna, buku,         
                          transaksi, pesan, dan   
                          ulasan                  

  SQL                 Mengelola data dengan   `database/`, `routes/`
                          `SELECT`, `INSERT`,     
                          `UPDATE`, `DELETE`, dan 
                          `JOIN`                  

  Session             Menjaga status login    `routes/auth.py`,
                          pengguna                `app.py`

  Password hashing    Menyimpan password      `routes/auth.py`
                          dalam bentuk hash       

  Decorator           Menggunakan             `helpers.py`
                          `@login_required` untuk 
                          membatasi akses         

  HTML dan CSS        Membentuk struktur dan  `templates/`, `static/`
                          tampilan antarmuka web  

  Bootstrap 5         Membantu penyusunan     `templates/`
                          layout dan komponen     
                          antarmuka               

  JavaScript          Mendukung interaksi     `static/`, `templates/`
                          kecil pada antarmuka    

  Git dan GitHub      Mengelola versi kode    Repository
                          dan kolaborasi melalui  
                          branch serta pull       
                          request                 
  -----------------------------------------------------------------------

# Alur Kerja Aplikasi

1.  Pengguna membuka halaman melalui browser.
2.  Browser mengirim request ke URL tertentu.
3.  Flask mencocokkan URL dengan route yang sesuai.
4.  Route memeriksa session dan memvalidasi input.
5.  Route menjalankan query SQL untuk membaca atau mengubah data pada
    SQLite.
6.  Data dikirim ke template Jinja2 untuk ditampilkan sebagai halaman
    HTML.
7.  Jika pengguna melakukan aksi yang mengubah data, aplikasi menyimpan
    perubahan dan mengarahkan pengguna ke halaman hasil.

------------------------------------------------------------------------

7. Arsitektur dan Struktur Proyek

Bookspace menggunakan arsitektur modular berbasis Flask Blueprint.
Setiap modul fitur diletakkan pada file route tersendiri agar kode mudah
dibaca, diuji, dan dikembangkan bersama.

# Gambaran Struktur Folder

``` text
bookspace/
├── app.py
├── helpers.py
├── requirements.txt
├── README.md
├── .gitignore
├── database/
│   ├── db.py
│   ├── schema.sql
│   └── bookspace.db
├── routes/
│   ├── auth.py
│   ├── owner.py
│   ├── renter.py
│   ├── borrow.py
│   ├── incoming.py
│   ├── my_requests.py
│   ├── profile.py
│   ├── chat.py
│   ├── bookmarks.py
│   └── reviews.py
├── static/
│   └── css/
│       └── style.css
└── templates/
    ├── base.html
    ├── index.html
    ├── auth/
    ├── owner/
    ├── renter/
    ├── profile/
    ├── incoming/
    ├── chat/
    ├── my_requests/
    └── bookmarks/
```

# Database

Bookspace menggunakan SQLite sebagai database relasional. Database
menyimpan informasi akun pengguna, buku, transaksi peminjaman,
pembayaran, perpanjangan, pesan, bookmark, dan ulasan sesuai tabel yang
tersedia pada skema akhir.

Relasi antartabel menghubungkan pengguna dengan buku dan transaksi. Satu
akun dapat menjadi pemilik pada suatu transaksi dan peminjam pada
transaksi lainnya.

# Gambaran Alur Status Transaksi

``` text
Pending
├── Approved
│   ├── Cancelled (sebelum serah terima, sesuai aturan pembatalan)
│   └── Ongoing (setelah serah terima)
│       └── Returned
│           └── Completed
├── Rejected
└── Cancelled
```

Status dan transisi aktual mengikuti implementasi pada
`database/schema.sql` dan route transaksi.

------------------------------------------------------------------------

8. Instalasi dan Cara Menjalankan

# Prasyarat

-   Python 3.10 atau versi lebih baru.
-   Git.
-   Browser.
-   Koneksi internet untuk memuat aset eksternal yang digunakan
    antarmuka.

# Windows (PowerShell)

``` powershell
git clone https://github.com/eipkawai/bookspace.git
cd bookspace

python -m venv venv
.\venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
python app.py
```

Buka `http://127.0.0.1:5000` pada browser.

# macOS atau Linux

``` bash
git clone https://github.com/eipkawai/bookspace.git
cd bookspace

python3 -m venv venv
source venv/bin/activate

python -m pip install -r requirements.txt
python app.py
```

Kemudian buka `http://127.0.0.1:5000`.

------------------------------------------------------------------------

9. Alur Penggunaan

Untuk mendemonstrasikan fitur Bookspace, siapkan setidaknya dua akun pengguna: satu sebagai pemilik buku dan satu sebagai peminjam.
A. Registrasi dan Pengaturan Profil
1.	Pengguna membuat akun dan login.
2.	Pengguna melengkapi informasi profil, seperti nama, username, bio, dan kota.
3.	Pengguna melakukan verifikasi email apabila diminta.
4.	Pengguna dapat membuka Reader Profile dengan mengeklik username untuk melihat informasi profil, statistik membaca, teman, badge, koleksi buku, dan ulasan.

B. Menawarkan dan Menemukan Buku
5.	Pemilik membuka My Shelf dan memilih opsi untuk menambahkan buku.
6.	Pemilik mengisi informasi buku, kondisi, kategori, harga peminjaman per minggu, dan durasi maksimal.
7.	Pengguna lain membuka Home & Catalog untuk mencari buku berdasarkan judul, penulis, atau kategori.
8.	Pengguna membuka detail buku untuk melihat informasi buku, pemilik, harga, dan ketersediaannya.

C. Pengajuan dan Persetujuan Peminjaman
9.	Peminjam memilih Request to Borrow pada halaman detail buku.
10.	Peminjam menentukan durasi peminjaman dan mengirimkan permintaan.
11.	Pemilik dapat melihat permintaan melalui Incoming, kemudian menyetujui atau menolaknya.
12.	Setelah permintaan diajukan, fitur chat dapat digunakan oleh kedua pihak untuk berkomunikasi mengenai peminjaman.

D. Pembayaran, Serah Terima, dan Pengembalian
13.	Setelah permintaan disetujui, peminjam menyelesaikan pembayaran melalui fitur pembayaran yang tersedia. Pembayaran dilakukan sebelum proses serah terima buku.
14.	Setelah pembayaran, proses serah terima dilakukan dan dikonfirmasi oleh peminjam.
15.	Selama masa peminjaman, pengguna dapat memantau informasi transaksi dan mengajukan perpanjangan apabila memenuhi ketentuan.
16.	Setelah buku dikembalikan, pemilik mengonfirmasi pengembalian melalui sistem.
17.	Transaksi diselesaikan dan pengguna dapat memberikan ulasan kepada pihak lain berdasarkan pengalaman transaksi tersebut.

E. Aktivitas Sosial dan Perjalanan Membaca
18.	Pengguna dapat menemukan pembaca lain, menambahkan teman, dan berkomunikasi melalui direct message (DM).
19.	Pengguna dapat membuka Reader Profile milik pengguna lain untuk melihat informasi dan aktivitas membaca mereka.
20.	Pengguna dapat menambahkan buku yang telah selesai dibaca melalui Reading Passport.
21.	Setiap penambahan buku yang telah dibaca akan memperbarui statistik membaca dan membantu pengguna memperoleh badge sesuai pencapaiannya.
22.	Pengguna juga dapat melihat buku yang sedang ditawarkan, daftar teman, serta ulasan yang diterima melalui halaman profil.

------------------------------------------------------------------------

10. Validasi, Error Handling, dan Keamanan

  -----------------------------------------------------------------------
  Aspek                               Penerapan
  ----------------------------------- -----------------------------------
  Validasi input                      Memeriksa kolom wajib, format
                                      input, pilihan harga, durasi
                                      peminjaman, rating, dan panjang
                                      komentar

  Penanganan error                    Menggunakan `try/except` dan
                                      menampilkan pesan melalui `flash`

  Autentikasi                         Menggunakan session untuk mengenali
                                      pengguna yang login

  Otorisasi                           Memeriksa identitas pemilik atau
                                      peserta transaksi sebelum
                                      mengizinkan aksi

  Keamanan password                   Menggunakan password hashing

  Keamanan query                      Menggunakan parameter pada query
                                      SQL

  Konsistensi transaksi               Memeriksa status transaksi sebelum
                                      melakukan perubahan

  Pencegahan permintaan ganda         Memeriksa transaksi aktif sebelum
                                      menerima permintaan peminjaman baru

  Pembatasan akses                    Menggunakan `login_required` pada
                                      halaman yang memerlukan autentikasi
  -----------------------------------------------------------------------

Verifikasi email dan pembayaran pada proyek ini merupakan simulasi,
bukan layanan produksi.

------------------------------------------------------------------------

11. Pembagian Tugas

Pembagian tugas dilakukan berdasarkan modul agar anggota dapat
mengembangkan fitur secara paralel. Isi nama dan NPM sesuai identitas
anggota kelompok.

  ------------------------------------------------------------------------------------------------
  Anggota           NPM               GitHub                                     Tanggung jawab
  ----------------- ----------------- ------------------------------------------ -----------------
  \[Eiko Luna Kawai]    \[2606806396\]     \[(https://github.com/eipkawai)]\   Autentikasi,
                                                                                 kelola buku,
                                                                                 pengajuan pinjam,
                                                                                 permintaan masuk,
                                                                                 serah terima dan
                                                                                 pengembalian,
                                                                                 serta integrasi
                                                                                 antarmuka utama

  \[Raisya Sekarwangi Trizahra\]    \[2606860025\]     \[(https://github.com/raisyasekar)]\                                                                  Katalog dan
                                                                                 pencarian, detail
                                                                                 buku, permintaan
                                                                                 saya dan
                                                                                 pembatalan,
                                                                                 pembayaran,
                                                                                 perpanjangan,
                                                                                 serta riwayat
                                                                                 transaksi

  \[Rifdah Karimah\]    \[2606888433\]     \[https://github.com/RKarimah\]                                                                     Profil dan
                                                                                 verifikasi email,
                                                                                 chat, bookmark
                                                                                 membaca, rating
                                                                                 buku, serta
                                                                                 ulasan transaksi
  ------------------------------------------------------------------------------------------------


------------------------------------------------------------------------

12. Video Presentasi

Tautan video: \[https://youtu.be/csnVNyyAM4I?si=cMjWF6vVs1GPPfvd\]

------------------------------------------------------------------------

14. Keterbatasan dan Pengembangan

Bookspace merupakan proyek akademik yang dikembangkan untuk menerapkan
materi pemrograman dan membangun prototipe aplikasi web. Beberapa
keterbatasan dan peluang pengembangan antara lain:

-   Verifikasi email masih berupa simulasi. Sistem belum menggunakan
    layanan pengiriman email produksi.
-   Pembayaran masih berupa simulasi. Aplikasi belum memproses
    pembayaran uang sungguhan.
-   Server pengembangan. Aplikasi memerlukan konfigurasi tambahan
    sebelum digunakan sebagai layanan publik.
-   Keamanan aplikasi. Perlindungan tambahan seperti CSRF,
    pengelolaan secret key, dan pengujian keamanan perlu diperkuat
    sebelum penggunaan nyata.
-   Chat belum real-time. Percakapan masih bergantung pada pemuatan
    ulang halaman jika demikian kondisi implementasi akhir.
-   Pengembangan fitur. Notifikasi, unggah foto buku, pencarian
    lanjutan, dan pelaporan pengguna dapat dipertimbangkan pada
    pengembangan berikutnya.
