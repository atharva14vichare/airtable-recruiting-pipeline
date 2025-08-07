#!/usr/bin/env python3
"""
Script to recreate test data for the shortlisting automation
This script creates the same test data used in the validation tests
"""

import os
from dotenv import load_dotenv
from pyairtable import Api
from datetime import datetime, timedelta

# Load environment variables
load_dotenv()

# Initialize API
api = Api(os.getenv("AIRTABLE_API_KEY"))
base = api.base(os.getenv("AIRTABLE_BASE_ID"))

applicants_table = base.table("Applicants")
personal_table = base.table("Personal Details")
experience_table = base.table("Work Experience")
salary_table = base.table("Salary Preferences")

def recreate_test_data():
    """Recreate the test data used in validation"""
    print("🚀 Recreating test data for shortlisting automation...")
    
    # Use the same candidate ID from the original test
    candidate_id = "rec8T3ecqXLwf6knM"
    print(f"📋 Using candidate: {candidate_id}")
    
    try:
        # 1. Create Personal Details record
        print("\n1️⃣ Creating Personal Details...")
        personal_data = {
            "Full Name": "John Smith",
            "Email": "john.smith@example.com",
            "Location": "San Francisco, US",
            "LinkedIn": "https://linkedin.com/in/johnsmith"
        }
        
        personal_record = personal_table.create(personal_data)
        personal_id = personal_record['id']
        print(f"✅ Created Personal Details: {personal_id}")
        
        # 2. Create Work Experience records
        print("\n2️⃣ Creating Work Experience...")
        
        # Calculate dates for 5+ years of experience
        end_date = datetime.now()
        start_date_google = end_date - timedelta(days=365*3)  # 3 years at Google
        start_date_previous = start_date_google - timedelta(days=365*2)  # 2 years previous
        
        experience_records = [
            {
                "Company": "Google",
                "Title": "Senior Software Engineer",
                "Start Date": start_date_google.strftime("%Y-%m-%d"),
                "End Date": end_date.strftime("%Y-%m-%d"),
                "Technologies": "Python, JavaScript, React, Node.js"
            },
            {
                "Company": "Tech Startup Inc",
                "Title": "Software Engineer",
                "Start Date": start_date_previous.strftime("%Y-%m-%d"),
                "End Date": start_date_google.strftime("%Y-%m-%d"),
                "Technologies": "Python, Django, PostgreSQL"
            }
        ]
        
        created_experience = experience_table.batch_create(experience_records)
        experience_ids = [record['id'] for record in created_experience]
        print(f"✅ Created {len(created_experience)} Work Experience records")
        
        # 3. Create Salary Preferences record
        print("\n3️⃣ Creating Salary Preferences...")
        salary_data = {
            "Preferred Rate": 85,
            "Availability (hrs/wk)": 30
        }
        
        salary_record = salary_table.create(salary_data)
        salary_id = salary_record['id']
        print(f"✅ Created Salary Preferences: {salary_id}")
        
        # 4. Update the applicant record with links
        print("\n4️⃣ Linking records to applicant...")
        update_data = {
            "Link to Personal Details": [personal_id],
            "Link to Work Experience": experience_ids,
            "Link to Salary Pref": [salary_id],
            "Ready for Processing": True
        }
        
        applicants_table.update(candidate_id, update_data)
        print(f"✅ Updated applicant with all links")
        
        # 5. Clear any existing compressed JSON
        applicants_table.update(candidate_id, {
            "Compressed JSON": ""
        })
        print(f"✅ Cleared existing compressed JSON")
        
        print(f"\n🎉 Test data recreated successfully!")
        print(f"📋 Candidate ID: {candidate_id}")
        print(f"🔗 Personal Details: {personal_id}")
        print(f"🔗 Work Experience: {len(experience_ids)} records")
        print(f"🔗 Salary Preferences: {salary_id}")
        print(f"\n💡 Now run: python compress.py")
        
        # Save the record IDs to a file for reference
        with open("test_data_records.txt", "w") as f:
            f.write(f"Test Data Records - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"==========================================\n")
            f.write(f"Candidate ID: {candidate_id}\n")
            f.write(f"Personal Details: {personal_id}\n")
            f.write(f"Work Experience: {', '.join(experience_ids)}\n")
            f.write(f"Salary Preferences: {salary_id}\n")
            f.write(f"\nTo test the automation:\n")
            f.write(f"1. Run: python compress.py\n")
            f.write(f"2. Check the Shortlisted Leads table\n")
            f.write(f"3. Verify the candidate was shortlisted\n")
        
        print(f"📄 Record IDs saved to: test_data_records.txt")
        
        return candidate_id
        
    except Exception as e:
        print(f"❌ Error recreating test data: {e}")
        import traceback
        traceback.print_exc()
        return None

def verify_test_data(candidate_id):
    """Verify the test data was created correctly"""
    print(f"\n🔍 Verifying test data for candidate {candidate_id}...")
    
    try:
        applicant = applicants_table.get(candidate_id)
        fields = applicant.get('fields', {})
        
        print(f"✅ Applicant record found")
        print(f"   Ready for Processing: {fields.get('Ready for Processing', False)}")
        print(f"   Compressed JSON: {'Has data' if fields.get('Compressed JSON') else 'Empty'}")
        
        # Check linked records
        personal_links = fields.get('Link to Personal Details', [])
        experience_links = fields.get('Link to Work Experience', [])
        salary_links = fields.get('Link to Salary Pref', [])
        
        print(f"   Personal Details links: {len(personal_links)}")
        print(f"   Work Experience links: {len(experience_links)}")
        print(f"   Salary Preferences links: {len(salary_links)}")
        
        if personal_links:
            personal = personal_table.get(personal_links[0])
            print(f"   📍 Location: {personal['fields'].get('Location', 'N/A')}")
        
        if salary_links:
            salary = salary_table.get(salary_links[0])
            print(f"   💰 Rate: ${salary['fields'].get('Preferred Rate', 'N/A')}/hr")
            print(f"   ⏰ Availability: {salary['fields'].get('Availability (hrs/wk)', 'N/A')} hrs/wk")
        
        if experience_links:
            print(f"   🏢 Companies:")
            for exp_id in experience_links:
                exp = experience_table.get(exp_id)
                company = exp['fields'].get('Company', 'N/A')
                print(f"      - {company}")
        
        print(f"\n✅ Test data verification complete!")
        
    except Exception as e:
        print(f"❌ Error verifying test data: {e}")

if __name__ == '__main__':
    candidate_id = recreate_test_data()
    if candidate_id:
        verify_test_data(candidate_id) 