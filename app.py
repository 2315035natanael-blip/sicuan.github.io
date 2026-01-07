from flask import Flask, render_template, request, redirect, url_for, session, flash
import json
import re

from markowitz import generate_markowitz_recommendation
from realtime_market import get_all_market_trends

app = Flask(__name__)
app.secret_key = 'sicuan_secret_key'

# ======================
# UTIL
# ======================
def format_rupiah(angka):
    try:
        angka = int(angka)
        return f"Rp {angka:,.0f}".replace(",", ".")
    except:
        return angka

# ======================
# HOME
# ======================
@app.route('/')
def home():
    session.pop('profil', None)
    return render_template('home.html')

@app.route('/about')
def about():
    return render_template('about.html')

# ======================
# CONTACT (TANPA EMAIL AGAR AMAN DI HOSTING)
# ======================
@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        flash("Pesan Anda berhasil dikirim. Terima kasih atas masukannya.")
        return redirect(url_for('contact'))
    return render_template('contact.html')

# ======================
# DATA USER
# ======================
@app.route('/start', methods=['GET', 'POST'])
def start():
    if request.method == 'POST':
        nohp = request.form['nohp']
        email = request.form['email']

        if not re.fullmatch(r'\d{1,13}', nohp):
            flash('Nomor HP harus berupa angka dan maksimal 13 digit')
            return redirect(url_for('start'))

        if not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            flash('Email tidak valid')
            return redirect(url_for('start'))

        session['user'] = request.form.to_dict()
        return redirect(url_for('advisor'))

    return render_template('form.html')

# ======================
# PROFIL RISIKO
# ======================
@app.route('/profil', methods=['GET', 'POST'])
def profil_form():
    if request.method == 'POST':
        try:
            total = sum(int(request.form.get(f'q{i}', 0)) for i in range(1, 9))

            if total <= 14:
                profil = "Konservatif"
            elif total <= 21:
                profil = "Moderat"
            else:
                profil = "Agresif"

            session['profil'] = profil
            flash(f"Profil Risiko Anda: {profil}")
            return redirect(url_for('advisor'))
        except:
            flash("Terdapat kesalahan pada pengisian.")
            return redirect(url_for('profil_form'))

    return render_template('profil_form.html')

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

        total_bulan = waktu_angka if waktu_satuan == 'bulan' else waktu_angka * 12

        kekurangan = max(target - dana_awal, 0)
        kebutuhan_bulanan = kekurangan // total_bulan if total_bulan > 0 else kekurangan

        expected_return = {
            "Konservatif": 0.05,
            "Moderat": 0.10,
            "Agresif": 0.18
        }[profil]

        estimasi_setahun = dana_awal * (1 + expected_return)
        realistis = estimasi_setahun + (kebutuhan_bulanan * total_bulan) >= target

        recommendation = generate_markowitz_recommendation(profil, dana_awal)
        market_trends = get_all_market_trends()

        entry = {
            **session['user'],
            'tujuan': tujuan,
            'dana_awal': dana_awal,
            'target': target,
            'waktu_angka': waktu_angka,
            'waktu_satuan': waktu_satuan,
            'profil': profil
        }

        try:
            with open('data.json', 'r+') as f:
                data = json.load(f)
                data.append(entry)
                f.seek(0)
                json.dump(data, f, indent=4)
        except:
            with open('data.json', 'w') as f:
                json.dump([entry], f, indent=4)

        return render_template(
            'advisor_result.html',
            data=entry,
            recommendation=recommendation,
            market_trends=market_trends,
            kebutuhan_bulanan=kebutuhan_bulanan,
            realistis=realistis,
            format_rupiah=format_rupiah
        )

    return render_template('advisor.html')

# ======================
# ADMIN
# ======================
ADMIN_CREDENTIALS = {'username': 'admin', 'password': 'admin123'}

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        if request.form.get('username') == ADMIN_CREDENTIALS['username'] and request.form.get('password') == ADMIN_CREDENTIALS['password']:
            session['admin'] = True
            return redirect(url_for('dashboard'))
        return render_template('admin_login.html', error="Username atau password salah")
    return render_template('admin_login.html')

@app.route('/dashboard')
def dashboard():
    if not session.get('admin'):
        return redirect(url_for('admin'))

    try:
        with open('data.json') as f:
            data = json.load(f)
    except:
        data = []

    return render_template('admin_dashboard.html', users=data, format_rupiah=format_rupiah)

# ======================
# RUN (UNTUK HOSTING)
# ======================
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)