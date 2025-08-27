# db_manager.py
import sqlite3
import os
from datetime import datetime

DB_FILE = "renal_tracker.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    # All tables are now included
    cursor.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, password TEXT NOT NULL, role TEXT NOT NULL, full_name TEXT, id_number TEXT, birthday TEXT, contact_number TEXT, email TEXT, position TEXT, profile_picture_path TEXT)")
    cursor.execute("CREATE TABLE IF NOT EXISTS patients (id INTEGER PRIMARY KEY AUTOINCREMENT, full_name TEXT NOT NULL, date_of_birth TEXT NOT NULL, gender TEXT, contact_number TEXT, marital_status TEXT, address TEXT, emergency_contact_person TEXT, emergency_contact_hotline TEXT, registration_date TEXT NOT NULL, status TEXT DEFAULT 'Active', diagnosis TEXT, attending_physician TEXT, patient_type TEXT NOT NULL)")
    cursor.execute("CREATE TABLE IF NOT EXISTS endorsements (id INTEGER PRIMARY KEY AUTOINCREMENT, patient_id INTEGER NOT NULL, endorsing_staff TEXT NOT NULL, endorsement_notes TEXT NOT NULL, timestamp TEXT NOT NULL, FOREIGN KEY (patient_id) REFERENCES patients (id))")
    cursor.execute("CREATE TABLE IF NOT EXISTS lab_entries (id INTEGER PRIMARY KEY AUTOINCREMENT, patient_id INTEGER NOT NULL, staff_name TEXT NOT NULL, timestamp TEXT NOT NULL, FOREIGN KEY (patient_id) REFERENCES patients (id))")
    cursor.execute("CREATE TABLE IF NOT EXISTS lab_results (id INTEGER PRIMARY KEY AUTOINCREMENT, lab_entry_id INTEGER NOT NULL, test_name TEXT NOT NULL, test_value TEXT NOT NULL, FOREIGN KEY (lab_entry_id) REFERENCES lab_entries (id))")
    cursor.execute("CREATE TABLE IF NOT EXISTS diagnostic_reports (id INTEGER PRIMARY KEY AUTOINCREMENT, patient_id INTEGER NOT NULL, report_type TEXT NOT NULL, specific_type TEXT, findings TEXT NOT NULL, report_date TEXT NOT NULL, staff_name TEXT NOT NULL, FOREIGN KEY (patient_id) REFERENCES patients (id))")
    cursor.execute("CREATE TABLE IF NOT EXISTS reports_log (id INTEGER PRIMARY KEY AUTOINCREMENT, report_type TEXT NOT NULL, patient_id INTEGER, generated_by TEXT NOT NULL, timestamp TEXT NOT NULL)")
    cursor.execute("CREATE TABLE IF NOT EXISTS app_settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    cursor.execute("CREATE TABLE IF NOT EXISTS activity_log (id INTEGER PRIMARY KEY AUTOINCREMENT, staff_name TEXT NOT NULL, action TEXT NOT NULL, timestamp TEXT NOT NULL)")
    cursor.execute("CREATE TABLE IF NOT EXISTS medications (id INTEGER PRIMARY KEY AUTOINCREMENT, patient_id INTEGER NOT NULL, drug_name TEXT NOT NULL, dosage TEXT, frequency TEXT, end_date TEXT, FOREIGN KEY (patient_id) REFERENCES patients (id))")

    # --- ADD DEFAULT THEME SETTING ---
    cursor.execute("INSERT OR IGNORE INTO app_settings (key, value) VALUES ('theme', 'Light')")
    cursor.execute("INSERT OR IGNORE INTO app_settings (key, value) VALUES ('total_patient_slots', '100')")
    
    cursor.execute("SELECT * FROM users WHERE username = 'admin'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users (username, password, role, full_name, position) VALUES (?, ?, ?, ?, ?)",
                       ("admin", "admin123", "admin", "Administrator", "System Admin"))
    conn.commit()
    conn.close()

# --- NEW SAVE SETTING FUNCTION ---
def save_setting(key, value):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO app_settings (key, value) VALUES (?, ?)", (key, value))
    conn.commit()
    conn.close()

# (The rest of the file is unchanged)
def log_activity(staff_name, action):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("INSERT INTO activity_log (staff_name, action, timestamp) VALUES (?, ?, ?)", (staff_name, action, timestamp))
    conn.commit()
    conn.close()
def get_recent_activity(limit=10):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT staff_name, action, timestamp FROM activity_log ORDER BY timestamp DESC LIMIT ?", (limit,))
    return cursor.fetchall()
def get_setting(key):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT value FROM app_settings WHERE key=?", (key,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None
def log_report_generation(report_type, patient_id, staff_name):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("INSERT INTO reports_log (report_type, patient_id, generated_by, timestamp) VALUES (?, ?, ?, ?)", (report_type, patient_id, staff_name, timestamp))
    conn.commit()
    conn.close()
def count_patients(patient_type=None, status='Active'):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    query = "SELECT COUNT(id) FROM patients WHERE status=?"
    params = [status]
    if patient_type:
        query += " AND patient_type=?"
        params.append(patient_type)
    cursor.execute(query, params)
    return cursor.fetchone()[0]
def count_reports_generated_today():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    today_str = datetime.now().strftime("%Y-%m-%d")
    cursor.execute("SELECT COUNT(id) FROM reports_log WHERE date(timestamp) = ?", (today_str,))
    return cursor.fetchone()[0]
def validate_user(username, password):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT role FROM users WHERE username = ? AND password = ?", (username, password))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None
def get_user_by_username(username):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, full_name, username, role, id_number, birthday, contact_number, email, position, profile_picture_path FROM users WHERE username=?", (username,))
    user = cursor.fetchone()
    conn.close()
    return user
def get_user_by_id(user_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, full_name, username, role, id_number, birthday, contact_number, email, position, profile_picture_path FROM users WHERE id=?", (user_id,))
    user = cursor.fetchone()
    conn.close()
    return user
def get_all_users():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, full_name, username, role, id_number FROM users")
    users = cursor.fetchall()
    conn.close()
    return users
def add_user(full_name, username, password, role, id_number):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO users (full_name, username, password, role, id_number) VALUES (?, ?, ?, ?, ?)", (full_name, username, password, role, id_number))
        conn.commit()
        return True
    except sqlite3.IntegrityError: return False
    finally: conn.close()
def update_user(user_id, full_name, username, role, id_number, birthday, contact, email, position, pic_path, password=None):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    try:
        if password:
            cursor.execute("UPDATE users SET full_name=?, username=?, role=?, id_number=?, birthday=?, contact_number=?, email=?, position=?, profile_picture_path=?, password=? WHERE id=?", (full_name, username, role, id_number, birthday, contact, email, position, pic_path, password, user_id))
        else:
            cursor.execute("UPDATE users SET full_name=?, username=?, role=?, id_number=?, birthday=?, contact_number=?, email=?, position=?, profile_picture_path=? WHERE id=?", (full_name, username, role, id_number, birthday, contact, email, position, pic_path, user_id))
        conn.commit()
        return True
    except sqlite3.IntegrityError: return False
    finally: conn.close()
def delete_user(user_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id=?", (user_id,))
    conn.commit()
    conn.close()
def add_patient(full_name, dob, gender, contact, marital_status, address, ec_person, ec_hotline, diagnosis, physician, patient_type):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    reg_date = datetime.now().strftime("%Y-%m-%d")
    cursor.execute("INSERT INTO patients (full_name, date_of_birth, gender, contact_number, marital_status, address, emergency_contact_person, emergency_contact_hotline, registration_date, status, diagnosis, attending_physician, patient_type) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Active', ?, ?, ?)", (full_name, dob, gender, contact, marital_status, address, ec_person, ec_hotline, reg_date, diagnosis, physician, patient_type))
    conn.commit()
    conn.close()
def get_all_patients(include_deceased=False):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    query = "SELECT id, full_name, date_of_birth, diagnosis, status FROM patients ORDER BY full_name"
    if not include_deceased:
        query = "SELECT id, full_name, date_of_birth, diagnosis, status FROM patients WHERE status = 'Active' ORDER BY full_name"
    cursor.execute(query)
    patients = cursor.fetchall()
    conn.close()
    return patients
def get_patient_by_id(patient_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM patients WHERE id=?", (patient_id,))
    patient = cursor.fetchone()
    conn.close()
    return patient
def update_patient(patient_id, full_name, dob, gender, contact, marital_status, address, ec_person, ec_hotline, status, diagnosis, physician, patient_type):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("UPDATE patients SET full_name=?, date_of_birth=?, gender=?, contact_number=?, marital_status=?, address=?, emergency_contact_person=?, emergency_contact_hotline=?, status=?, diagnosis=?, attending_physician=?, patient_type=? WHERE id=?", (full_name, dob, gender, contact, marital_status, address, ec_person, ec_hotline, status, diagnosis, physician, patient_type, patient_id))
    conn.commit()
    conn.close()
def delete_patient(patient_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM patients WHERE id=?", (patient_id,))
    conn.commit()
    conn.close()
def search_patients(query, include_deceased=False):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    base_query = "SELECT id, full_name, date_of_birth, diagnosis, status FROM patients WHERE (full_name LIKE ? OR diagnosis LIKE ?)"
    params = (f'%{query}%', f'%{query}%')
    if not include_deceased:
        base_query += " AND status = 'Active'"
    base_query += " ORDER BY full_name"
    cursor.execute(base_query, params)
    patients = cursor.fetchall()
    conn.close()
    return patients
def add_endorsement(patient_id, staff_name, notes):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("INSERT INTO endorsements (patient_id, endorsing_staff, endorsement_notes, timestamp) VALUES (?, ?, ?, ?)", (patient_id, staff_name, notes, timestamp))
    conn.commit()
    conn.close()
def get_endorsements_for_patient(patient_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT endorsing_staff, endorsement_notes, timestamp FROM endorsements WHERE patient_id=? ORDER BY timestamp DESC", (patient_id,))
    endorsements = cursor.fetchall()
    conn.close()
    return endorsements
def add_diagnostic_report(patient_id, report_type, specific_type, findings, report_date, staff_name):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO diagnostic_reports (patient_id, report_type, specific_type, findings, report_date, staff_name) VALUES (?, ?, ?, ?, ?, ?)", (patient_id, report_type, specific_type, findings, report_date, staff_name))
    conn.commit()
    conn.close()
def get_diagnostic_reports(patient_id, report_type):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, specific_type, findings, report_date, staff_name FROM diagnostic_reports WHERE patient_id=? AND report_type=? ORDER BY report_date DESC", (patient_id, report_type))
    return cursor.fetchall()
def delete_diagnostic_report(report_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM diagnostic_reports WHERE id=?", (report_id,))
    conn.commit()
    conn.close()
def add_lab_entry(patient_id, staff_name, results_dict):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("INSERT INTO lab_entries (patient_id, staff_name, timestamp) VALUES (?, ?, ?)", (patient_id, staff_name, timestamp))
    lab_entry_id = cursor.lastrowid
    for test_name, test_value in results_dict.items():
        if test_value:
            cursor.execute("INSERT INTO lab_results (lab_entry_id, test_name, test_value) VALUES (?, ?, ?)", (lab_entry_id, test_name, test_value))
    conn.commit()
    conn.close()
def get_lab_entries_for_patient(patient_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, staff_name, timestamp FROM lab_entries WHERE patient_id=? ORDER BY timestamp DESC", (patient_id,))
    return cursor.fetchall()
def get_lab_results_for_entry(lab_entry_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT test_name, test_value FROM lab_results WHERE lab_entry_id=?", (lab_entry_id,))
    return cursor.fetchall()
def get_latest_lab_entry_for_patient(patient_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, staff_name, timestamp FROM lab_entries WHERE patient_id=? ORDER BY timestamp DESC LIMIT 1", (patient_id,))
    return cursor.fetchone()
def get_latest_diagnostic_reports(patient_id, limit=5):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT report_type, specific_type, findings, report_date FROM diagnostic_reports WHERE patient_id=? ORDER BY report_date DESC LIMIT ?", (patient_id, limit))
    return cursor.fetchall()
def add_medication(patient_id, drug_name, dosage, frequency, end_date):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO medications (patient_id, drug_name, dosage, frequency, end_date) VALUES (?, ?, ?, ?, ?)",
                   (patient_id, drug_name, dosage, frequency, end_date))
    conn.commit()
    conn.close()
def get_medications_for_patient(patient_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, drug_name, dosage, frequency, end_date FROM medications WHERE patient_id=? ORDER BY drug_name", (patient_id,))
    return cursor.fetchall()
def delete_medication(medication_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM medications WHERE id=?", (medication_id,))
    conn.commit()
    conn.close()
def update_medication_end_date(medication_id, end_date):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("UPDATE medications SET end_date=? WHERE id=?", (end_date, medication_id))
    conn.commit()
    conn.close()

init_db()