import os
import json
from dotenv import load_dotenv
from pyairtable import Api

# --- (Load env vars and configure tables as in compress.py) ---
load_dotenv()
API_KEY = os.getenv("AIRTABLE_API_KEY")
BASE_ID = os.getenv("AIRTABLE_BASE_ID")

# Initialize API and tables using modern syntax
api = Api(API_KEY)
base = api.base(BASE_ID)

applicants_table = base.table("Applicants")
personal_table = base.table("Personal Details")
experience_table = base.table("Work Experience")
salary_table = base.table("Salary Preferences")


def decompress_json_to_tables(applicant_record_id: str):
    """
    Reads the Compressed JSON from an applicant and upserts records in child tables.
    """
    try:
        # Validate input
        if not applicant_record_id or applicant_record_id == "recXXXXXXXXXXXXXX":
            print("❌ Invalid record ID provided")
            return

        applicant_record = applicants_table.get(applicant_record_id)
        if not applicant_record:
            print(f"❌ Record {applicant_record_id} not found")
            return

        json_str = applicant_record.get('fields', {}).get('Compressed JSON')
        if not json_str:
            print(f"❌ No JSON found for applicant {applicant_record_id}. Skipping.")
            return

        try:
            data = json.loads(json_str)
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON format for applicant {applicant_record_id}: {e}")
            return

        print(f"🔄 Decompressing data for applicant {applicant_record_id}...")

        # 1. Upsert Personal Details
        personal_data = data.get('personal', {})
        personal_link_id = applicant_record.get('fields', {}).get('Link to Personal Details', [None])[0]
        if personal_data:
            personal_payload = {
                "Full Name": personal_data.get('name'),
                "Email": personal_data.get('email'),
                "Location": personal_data.get('location'),
                "LinkedIn": personal_data.get('linkedin'),
                "Applicant Link": [applicant_record_id]
            }
            if personal_link_id:
                personal_table.update(personal_link_id, personal_payload)
                print(f"  ✅ Updated Personal Details: {personal_link_id}")
            else:
                new_personal = personal_table.create(personal_payload)
                print(f"  ✅ Created Personal Details: {new_personal['id']}")

        # 2. Re-create Work Experience (Delete and Batch Create)
        experience_data = data.get('experience', [])
        existing_exp_ids = applicant_record.get('fields', {}).get('Link to Work Experience', [])
        if existing_exp_ids:
            experience_table.batch_delete(existing_exp_ids)
            print(f"  🗑️  Deleted {len(existing_exp_ids)} existing work experience records")
        
        if experience_data:
            new_exp_records = []
            for exp in experience_data:
                new_exp_records.append({
                    "Company": exp.get('company'),
                    "Title": exp.get('title'),
                    "Start Date": exp.get('start'),
                    "End Date": exp.get('end'),
                    "Technologies": exp.get('technologies'),
                    "Applicant Link": [applicant_record_id]
                })
            if new_exp_records:
                created_exp = experience_table.batch_create(new_exp_records)
                print(f"  ✅ Created {len(created_exp)} work experience records")
        
        # 3. Upsert Salary Preferences
        salary_data = data.get('salary', {})
        salary_link_id = applicant_record.get('fields', {}).get('Link to Salary Pref', [None])[0]
        if salary_data:
            salary_payload = {
                "Preferred Rate": salary_data.get('rate'),
                "Currency": salary_data.get('currency'),
                "Availability (hrs/wk)": salary_data.get('availability'),
                "Applicant Link": [applicant_record_id]
            }
            if salary_link_id:
                salary_table.update(salary_link_id, salary_payload)
                print(f"  ✅ Updated Salary Preferences: {salary_link_id}")
            else:
                new_salary = salary_table.create(salary_payload)
                print(f"  ✅ Created Salary Preferences: {new_salary['id']}")

        print(f"✅ Successfully decompressed JSON for applicant {applicant_record_id}")

    except Exception as e:
        print(f"❌ Error decompressing data for applicant {applicant_record_id}: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    # Find records that have compressed JSON data to decompress
    # Look for records that have "Compressed JSON" field populated
    records_with_json = applicants_table.all(
        formula="NOT({Compressed JSON}='')"
    )
    
    if not records_with_json:
        print("No records found with compressed JSON data.")
        print("You can manually specify a record ID to decompress:")
        print("decompress_json_to_tables('your_record_id_here')")
    else:
        print(f"Found {len(records_with_json)} records with compressed JSON data.")
        for record in records_with_json:
            print(f"Decompressing record: {record['id']}")
            decompress_json_to_tables(record['id'])
    
    # Example: Decompress a specific applicant's data (uncomment and replace with actual ID)
    # APPLICANT_ID_TO_DECOMPRESS = "recXXXXXXXXXXXXXX" 
    # decompress_json_to_tables(APPLICANT_ID_TO_DECOMPRESS)