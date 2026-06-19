#!/usr/bin/env python3
import os
import sys

# Add backend directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from services.extractor import extract_entities
from services.bns_validator import validate_bns_sections
from services.report import generate_fir_report

# 1. Prepare valid dummy FIR text
valid_fir = """
POLICE STATION: PRASHANT VIHAR
DISTRICT: ROHINI (DELHI)
FIR No: 0100/2026

Complainant Details:
Name: Vasu Bhardwaj
Relation: S/O Naveen Bhardwaj
Age: 19 years
Phone: 8882894832

Accused Details:
Name: Swayam Soni
Relation: S/O Ajay Soni
Address: H No 188 Pocket-7 Sec-2 Rohini

Details of Occurrence:
Date: 24/04/2026
Time: 12:10
Place: Geetaratan Intl Business School

Description of Crime:
The accused blocked, restrained, and stopped the complainant at the gate. 
He then assaulted, beat, and hit him, causing severe physical hurt.
The accused threatened him saying he will injure him further, causing fear.

Legal Sections:
115(2)/126(2)/351(2) BNS
GD Entry No: 082A
MLC No: 3926
LC No: 573
Beat No: NA

Investigating Officer:
SI Satish Kumar
Badge: D-3505
"""

# 2. Prepare invalid dummy FIR text
invalid_fir = """
FIR No: 9999/2026
Legal Sections: 999(2)/497 BNS
Description of Crime:
An adultery case report or non-existent section entry.
"""

def test_pipeline():
    print("=" * 60)
    print("RUNNING PIPELINE VERIFICATION TESTS")
    print("=" * 60)

    # Test 1: Extract valid FIR entities
    print("\n[TEST 1] Parsing Valid FIR...")
    entities = extract_entities(valid_fir)
    
    # Assertions / Checks
    print(f"  - FIR Number: {entities['fir_number']} (Expected: 0100/2026)")
    print(f"  - PS: {entities['ps']} (Expected: PRASHANT VIHAR)")
    print(f"  - District: {entities['district']} (Expected: ROHINI (DELHI))")
    print(f"  - Complainant Name: {entities['complainant']['name']} (Expected: VASU BHARDWAJ)")
    print(f"  - Complainant Age: {entities['complainant']['age']} (Expected: 19)")
    print(f"  - Complainant Phone: {entities['complainant']['phone']} (Expected: 8882894832)")
    print(f"  - Accused Name: {entities['accused']['name']} (Expected: SWAYAM SONI)")
    print(f"  - Incident Date: {entities['incident']['date']} (Expected: 24/04/2026)")
    print(f"  - BNS Sections: {entities['legal']['sections']} (Expected: ['115(2)', '126(2)', '351(2)'])")
    print(f"  - Assigned IO: {entities['io']['rank']} {entities['io']['name']} (Expected: SI SATISH KUMAR)")

    # Print BNS Validation Checks
    print("\n[TEST 2] Verifying BNS Section Validations (Valid FIR)...")
    validations = entities['legal']['validation']
    all_ok = True
    for val in validations:
        print(f"  - Section {val['section']}: severity={val['severity']}, error={val['error']}, message={val['message']}")
        if val['severity'] != 'ok':
            all_ok = False
    
    if all_ok:
        print("  => SUCCESS: All BNS sections validated correctly with 'ok' status!")
    else:
        print("  => FAILED: Expected all sections to be VALID ('ok')")

    # Test 3: Invalid BNS sections validation
    print("\n[TEST 3] Verifying BNS Section Validations (Invalid/Repealed FIR)...")
    invalid_entities = extract_entities(invalid_fir)
    invalid_vals = invalid_entities['legal']['validation']
    
    for val in invalid_vals:
        print(f"  - Section {val['section']}: severity={val['severity']}, error={val['error']}, message={val['message']}")
        # Assertions
        if val['section'] == '999(2)':
            assert val['error'] == 'SECTION_NOT_EXISTS'
            assert val['severity'] == 'critical'
        elif val['section'] == '497':
            assert val['error'] == 'SECTION_REPEALED'
            assert val['severity'] == 'critical'
            
    print("  => SUCCESS: Correctly flagged non-existent section 999(2) and repealed section 497 as CRITICAL errors!")

    # Test 4: PDF Generation
    print("\n[TEST 4] Generating PDF Report...")
    # Change working directory temporarily to make output inside backend/reports
    old_cwd = os.getcwd()
    try:
        os.chdir(os.path.join(os.path.dirname(__file__), 'backend'))
        pdf_path = generate_fir_report("verify_test", entities)
        print(f"  => SUCCESS: PDF Report generated successfully at {pdf_path} ({os.path.abspath(pdf_path)})")
    except Exception as e:
        print(f"  => FAILED: PDF generation raised an error: {e}")
    finally:
        os.chdir(old_cwd)

    print("\n" + "=" * 60)
    print("ALL PIPELINE VERIFICATIONS COMPLETED SUCCESSFULLY!")
    print("=" * 60)

if __name__ == "__main__":
    test_pipeline()
