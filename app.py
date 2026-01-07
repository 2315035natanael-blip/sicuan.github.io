from flask import Flask, render_template, request, redirect, url_for, session, flash
import json
import re
from flask_mail import Mail, Message

from markowitz import generate_markowitz_recommendation
from realtime_market import get_all_market_trends

app = Flask(__name__)
app.secret_key = 'sicuan_secret_key'

# ======================
# ADMIN
# ======================
ADMIN_CREDENTIALS = {
    'username': 'admin',
    'password': 'admin123'
}

# ======================
# EMAIL
# ======================
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = '2315035natanael@kanisius.sch.id'
app.config['MAIL_PASSWORD'] = 'puxn owdw qwcs sspo'

mail = Mail(app)

# ======================
# HELPER
# ======================
def format_rupiah(angka):
    try:
        angka = int(angka)
        return f"Rp {angka:,.0f}".replace(",", ".")
    except:
        return angka

# ======================
# ROUTES
# ======================
@app.route('/')
def home():
    session.clear()
    return render_template('home.html')

@app.route('/about')
def about():
    return render_template('about.html')

# ======================
# CONTACT
# ======================
@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        user_type = request.form['user_type']
        category = request.form['category']
        message = request.form['message']

        msg_admin = Message(
            subject=f"{category} dari {name} ({user_type})",
            sender=email,
            recipients=[app.config['MAIL_USERNAME']],
            body=message
        )
        mail.send(msg_admin)

        reply = Message(
            subject="Terima kasih telah menghubungi SiCuan",
            sender=app.config['MAIL_USERNAME'],
            recipients=[email],
            body=f"Halo {name}, pesan Anda telah kami terima."
        )
        mail.send(reply)

        flash("Pesan berhasil dikirim.")
        return redirect(url_for('contact'))

    return render_template('contact.html')

# ======================
# START
# ======================
@app.route('/start', methods=['GET', 'POST'])
def start():
    if request.method == 'POST':
        nama = request.form['nama']
        nohp = request.form['nohp']
        email = request.form['email']
        tipe = request.form['tipe']

        if not re.fullmatch(r'\d{10,13}', nohp):
            flash("Nomor HP tidak valid.")
            return redirect(url_for('start'))

        session['user'] = {
            'nama': nama,
            'nohp': nohp,
            'email': email,
            'tipe': tipe
        }

        return redirect(url_for('advisor'))

    return render_template('form.html')

# ======================
# ADVISOR
# ======================
@app.route('/advisor', methods=['GET', 'POST'])
def advisor():
    if not session.get('user'):
        return redirect(url_for('start'))

    if request.method == 'POST':

        if not session.get('profil'):
            flash("Isi profil risiko terlebih dahulu.")
            return redirect(url_for('advisor'))

        tujuan = request.form['tujuan']
        dana_awal = int(request.form['dana_awal'])
        target = int(request.form['harga'])
        waktu_angka = int(request.form['waktu_angka'])
        waktu_satuan = request.form['waktu_satuan']
        profil = session['profil']

        # =========================
        # HITUNG WAKTU (BULAN)
        # =========================
        total_bulan = waktu_angka if waktu_satuan == 'bulan' else waktu_angka * 12

        # =========================
        # HITUNG KEBUTUHAN
        # =========================
        kekurangan = max(target - dana_awal, 0)
        kebutuhan_bulanan = kekurangan // total_bulan if total_bulan > 0 else kekurangan

        # =========================
        # ESTIMASI REALISTIS (SIMPLE & AMAN)
        # =========================
        expected_return = {
            "Konservatif": 0.05,
            "Moderat": 0.10,
            "Agresif": 0.18
        }[profil]

        estimasi_setahun = dana_awal * (1 + expected_return)

        realistis = estimasi_setahun + (kebutuhan_bulanan * total_bulan) >= target

        # =========================
        # MARKOWITZ (PAKAI DANA SAAT INI)
        # =========================
        recommendation = generate_markowitz_recommendation(profil, dana_awal)
        market_trends = get_all_market_trends()

        # =========================
        # SIMPAN DATA
        # =========================
        entry = {
            **session['user'],
            'tujuan': tujuan,
            'dana_awal': dana_awal,
            'target': target,
            'waktu_angka': waktu_angka,
            'waktu_satuan': waktu_satuan,
            'profil': profil
        }

        with open('data.json', 'r+') as f:
            data = json.load(f)
            data.append(entry)
            f.seek(0)
            json.dump(data, f, indent=4)

        return render_template(
            'advisor_result.html',
            data=entry,
            recommendation=recommendation,
            market_trends=market_trends,
            kebutuhan_bulanan=kebutuhan_bulanan,
            realistis=realistis,
            estimasi_setahun=estimasi_setahun,
            format_rupiah=format_rupiah
        )

    return render_template('advisor.html')
# ======================
# PROFIL RISIKO
# ======================
@app.route('/profil', methods=['GET', 'POST'])
def profil_form():
    if request.method == 'POST':
        total = sum(int(request.form.get(f'q{i}', 0)) for i in range(1, 9))

        if total <= 14:
            profil = "Konservatif"
        elif total <= 21:
            profil = "Moderat"
        else:
            profil = "Agresif"

        session['profil'] = profil
        return redirect(url_for('advisor'))

    return render_template('profil_form.html')

# ======================
# ADMIN
# ======================
@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        if (
            request.form['username'] == ADMIN_CREDENTIALS['username']
            and request.form['password'] == ADMIN_CREDENTIALS['password']
        ):
            session['admin'] = True
            return redirect(url_for('dashboard'))

        return render_template('admin_login.html', error="Login gagal")

    return render_template('admin_login.html')

@app.route('/dashboard')
def dashboard():
    if not session.get('admin'):
        return redirect(url_for('admin'))

    with open('data.json') as f:
        data = json.load(f)

    return render_template('admin_dashboard.html', users=data, format_rupiah=format_rupiah)

# ======================
# RUN
# ======================
if __name__ == '__main__':
    try:
        open('data.json', 'r')
    except:
        with open('data.json', 'w') as f:
            json.dump([], f)

    app.run(debug=True)
