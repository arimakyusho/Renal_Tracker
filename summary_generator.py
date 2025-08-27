# summary_generator.py
from db_manager import (
    get_patient_by_id, get_medications_for_patient, 
    get_latest_lab_entry_for_patient, get_lab_results_for_entry,
    get_latest_diagnostic_reports
)

def generate_text_summary(patient_id):
    patient = get_patient_by_id(patient_id)
    if not patient:
        return "Error: Could not find patient data."

    summary = []

    # --- Patient Profile ---
    summary.append("--- PATIENT SUMMARY ---")
    summary.append(f"Name: {patient[1]}")
    summary.append(f"Status: {patient[10]}")
    summary.append(f"Diagnosis: {patient[11]}")
    summary.append(f"Attending Physician: {patient[12]}")
    summary.append("\n")

    # --- Medications ---
    summary.append("--- CURRENT MEDICATIONS ---")
    meds = get_medications_for_patient(patient_id)
    if meds:
        for _, drug, dosage, freq, end_date in meds:
            summary.append(f"- {drug} ({dosage}, {freq}) - Ends: {end_date if end_date else 'Ongoing'}")
    else:
        summary.append("No medications on record.")
    summary.append("\n")
    
    # --- Lab Values ---
    summary.append("--- MOST RECENT LAB VALUES ---")
    latest_lab_entry = get_latest_lab_entry_for_patient(patient_id)
    if latest_lab_entry:
        entry_id, staff, timestamp = latest_lab_entry
        summary.append(f"Entry from {timestamp} by {staff}:")
        results = get_lab_results_for_entry(entry_id)
        for test, value in results:
            summary.append(f"  - {test}: {value}")
    else:
        summary.append("No lab entries on record.")
    summary.append("\n")

    # --- Diagnostics ---
    summary.append("--- RECENT DIAGNOSTIC REPORTS ---")
    diagnostics = get_latest_diagnostic_reports(patient_id)
    if diagnostics:
        for r_type, s_type, findings, date in diagnostics:
            type_info = f"{r_type} - {s_type}" if s_type else r_type
            summary.append(f"- [{date}] {type_info}: {findings}")
    else:
        summary.append("No diagnostic reports on record.")
        
    return "\n".join(summary)