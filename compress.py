import os
import json
import time
import requests
from dotenv import load_dotenv
from pyairtable import Api

# Load environment variables
load_dotenv()

# Airtable configuration
API_KEY = os.getenv("AIRTABLE_API_KEY")
BASE_ID = os.getenv("AIRTABLE_BASE_ID")
LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_API_ENDPOINT = "https://api.openai.com/v1/chat/completions" # Example for OpenAI

# Initialize API and tables using modern syntax
api = Api(API_KEY)
base = api.base(BASE_ID)

applicants_table = base.table("Applicants")
personal_table = base.table("Personal Details")
experience_table = base.table("Work Experience")
salary_table = base.table("Salary Preferences")
shortlisted_leads_table = base.table("Shortlisted Leads")

# --- Shortlist Criteria Configuration ---
TIER_1_COMPANIES = {"google", "meta", "openai", "amazon", "microsoft", "apple", "netflix"}
MAX_RATE_USD = 100
MIN_AVAILABILITY_HRS = 20
ALLOWED_LOCATIONS = {"us", "canada", "uk", "germany", "india"}

def compress_applicant_data(applicant_record_id: str):
    """
    Gathers data for an applicant from linked tables and compresses it into a JSON object.
    """
    try:
        # Fetch the main applicant record to get linked record IDs
        applicant_record = applicants_table.get(applicant_record_id)
        applicant_fields = applicant_record['fields']

        # 1. Fetch Personal Details (one-to-one)
        personal_record_id = applicant_fields.get('Link to Personal Details', [None])[0]
        personal_data = {}
        if personal_record_id:
            personal_record = personal_table.get(personal_record_id)['fields']
            personal_data = {
                "name": personal_record.get('Full Name'),
                "email": personal_record.get('Email'),
                "location": personal_record.get('Location'),
                "linkedin": personal_record.get('LinkedIn')
            }

        # 2. Fetch Work Experience (one-to-many)
        experience_records_ids = applicant_fields.get('Link to Work Experience', [])
        experience_data = []
        if experience_records_ids:
            for record_id in experience_records_ids:
                exp_record = experience_table.get(record_id)['fields']
                experience_data.append({
                    "company": exp_record.get('Company'),
                    "title": exp_record.get('Title'),
                    "start": exp_record.get('Start Date'),
                    "end": exp_record.get('End Date'),
                    "technologies": exp_record.get('Technologies')
                })

        # 3. Fetch Salary Preferences (one-to-one)
        salary_record_id = applicant_fields.get('Link to Salary Pref', [None])[0]
        salary_data = {}
        if salary_record_id:
            salary_record = salary_table.get(salary_record_id)['fields']
            salary_data = {
                "rate": salary_record.get('Preferred Rate'),
                "currency": salary_record.get('Currency'),
                "availability": salary_record.get('Availability (hrs/wk)')
            }
        
        # Assemble the final JSON object
        compressed_json = {
            "personal": personal_data,
            "experience": experience_data,
            "salary": salary_data
        }

        # Update the applicant record with the compressed JSON
        update_payload = {
            "Compressed JSON": json.dumps(compressed_json, indent=2)
        }
        applicants_table.update(applicant_record_id, update_payload)
        print(f"Successfully compressed data for applicant {applicant_record_id}")
        return compressed_json

    except Exception as e:
        print(f"Error compressing data for applicant {applicant_record_id}: {e}")
        return None

def evaluate_shortlist_criteria(applicant_record_id: str, compressed_json: dict, total_experience: float):
    """
    Evaluates if an applicant meets the shortlisting criteria and creates a record in Shortlisted Leads if they do.
    """
    try:
        print(f"🔍 Evaluating shortlist criteria for applicant {applicant_record_id}...")
        
        # Extract data from compressed JSON
        personal_data = compressed_json.get('personal', {})
        experience_data = compressed_json.get('experience', [])
        salary_data = compressed_json.get('salary', {})
        
        # Initialize criteria checks
        criteria_met = []
        criteria_failed = []
        
        # 1. Check for Tier-1 company experience
        has_tier1_experience = False
        tier1_companies_found = []
        
        for exp in experience_data:
            company = exp.get('company', '').lower()
            for tier1_company in TIER_1_COMPANIES:
                if tier1_company in company:
                    has_tier1_experience = True
                    tier1_companies_found.append(exp.get('company', ''))
                    break
        
        if has_tier1_experience:
            criteria_met.append(f"✅ Tier-1 company experience: {', '.join(tier1_companies_found)}")
        else:
            criteria_failed.append("❌ No Tier-1 company experience")
        
        # 2. Check total experience (4+ years)
        if total_experience >= 4:
            criteria_met.append(f"✅ Sufficient experience: {total_experience} years")
        else:
            criteria_failed.append(f"❌ Insufficient experience: {total_experience} years (need 4+)")
        
        # 3. Check salary requirements
        rate = salary_data.get('rate')
        currency = salary_data.get('currency', '')
        if currency:
            currency = currency.upper()
        
        # For now, we'll be more flexible with currency since the field might not be set
        if rate is not None and rate <= MAX_RATE_USD:
            if currency == 'USD' or not currency:  # Accept USD or if currency not specified
                criteria_met.append(f"✅ Acceptable rate: ${rate}/hr {'USD' if currency == 'USD' else 'unspecified currency'}")
            else:
                criteria_failed.append(f"❌ Rate acceptable but wrong currency: ${rate}/hr {currency} (need USD)")
        else:
            if rate is None:
                criteria_failed.append(f"❌ No rate specified")
            else:
                criteria_failed.append(f"❌ Rate too high: ${rate}/hr {currency} (max ${MAX_RATE_USD})")
        
        # 4. Check availability
        availability = salary_data.get('availability')
        if availability is not None and availability >= MIN_AVAILABILITY_HRS:
            criteria_met.append(f"✅ Sufficient availability: {availability} hrs/wk")
        else:
            criteria_failed.append(f"❌ Insufficient availability: {availability} hrs/wk (need {MIN_AVAILABILITY_HRS}+)")
        
        # 5. Check location
        location = personal_data.get('location', '').lower()
        location_acceptable = any(allowed_loc in location for allowed_loc in ALLOWED_LOCATIONS)
        
        if location_acceptable:
            criteria_met.append(f"✅ Acceptable location: {personal_data.get('location', '')}")
        else:
            criteria_failed.append(f"❌ Unacceptable location: {personal_data.get('location', '')}")
        
        # Determine if all criteria are met
        all_criteria_met = len(criteria_failed) == 0
        
        if all_criteria_met:
            print(f"🎉 Applicant {applicant_record_id} meets all shortlist criteria!")
            
            # Create record in Shortlisted Leads table
            shortlist_payload = {
                "Applicant": [applicant_record_id],
                "Compressed JSON": json.dumps(compressed_json, indent=2),
                "Score Reason": "\n".join(criteria_met)
            }
            
            new_shortlist_record = shortlisted_leads_table.create(shortlist_payload)
            print(f"✅ Created shortlist record: {new_shortlist_record['id']}")
            
            # Note: Shortlist Status is a computed field, so we can't update it directly
            print(f"✅ Shortlist record created - status will update automatically")
            
        else:
            print(f"❌ Applicant {applicant_record_id} does not meet all criteria:")
            for failed in criteria_failed:
                print(f"   {failed}")
            
            # Note: Shortlist Status is a computed field, so we can't update it directly
            print(f"✅ Candidate rejected - status will update automatically")
        
        return all_criteria_met
        
    except Exception as e:
        print(f"❌ Error evaluating shortlist criteria for applicant {applicant_record_id}: {e}")
        import traceback
        traceback.print_exc()
        return False

def get_llm_evaluation(compressed_json: dict):
    """
    Sends candidate data to LLM for evaluation and returns structured analysis.
    """
    try:
        # Prepare the prompt for the LLM
        prompt = f"""
        Analyze this candidate's profile and provide a comprehensive evaluation:

        CANDIDATE DATA:
        {json.dumps(compressed_json, indent=2)}

        Please provide your analysis in the following JSON format:
        {{
            "summary": "A 2-3 sentence summary of the candidate's background and key strengths",
            "score": <number between 1-10>,
            "issues": "Any potential concerns or red flags (or 'None' if no issues)",
            "follow_ups": "Specific questions or areas to explore further (or 'None' if no follow-ups needed)"
        }}

        Focus on:
        - Technical skills and experience
        - Cultural fit indicators
        - Communication quality
        - Career progression
        - Any potential concerns
        """

        # Prepare the API request
        headers = {
            "Authorization": f"Bearer {LLM_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "gpt-3.5-turbo",
            "messages": [
                {
                    "role": "system",
                    "content": "You are an expert technical recruiter evaluating software engineering candidates. Provide objective, detailed analysis."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.3,
            "max_tokens": 1000
        }

        # Make the API call
        print(f"🤖 Sending data to LLM for evaluation...")
        
        # Add retry logic for rate limits
        max_retries = 3
        retry_delay = 2  # seconds
        
        for attempt in range(max_retries):
            try:
                response = requests.post(LLM_API_ENDPOINT, headers=headers, json=payload, timeout=30)
                
                if response.status_code == 429:  # Rate limit
                    if attempt < max_retries - 1:
                        print(f"⚠️ Rate limit hit, retrying in {retry_delay} seconds... (attempt {attempt + 1}/{max_retries})")
                        time.sleep(retry_delay)
                        retry_delay *= 2  # Exponential backoff
                        continue
                    else:
                        print(f"❌ Rate limit exceeded after {max_retries} attempts")
                        return None
                
                response.raise_for_status()
                break  # Success, exit retry loop
                
            except requests.exceptions.RequestException as e:
                if attempt < max_retries - 1:
                    print(f"⚠️ Request failed, retrying in {retry_delay} seconds... (attempt {attempt + 1}/{max_retries})")
                    time.sleep(retry_delay)
                    retry_delay *= 2
                    continue
                else:
                    raise e
        
        # Parse the response
        result = response.json()
        llm_response = result['choices'][0]['message']['content']
        
        # Extract JSON from the response
        try:
            # Try to parse the response as JSON
            evaluation = json.loads(llm_response)
        except json.JSONDecodeError:
            # If direct JSON parsing fails, try to extract JSON from the text
            import re
            json_match = re.search(r'\{.*\}', llm_response, re.DOTALL)
            if json_match:
                evaluation = json.loads(json_match.group())
            else:
                raise ValueError("Could not extract JSON from LLM response")
        
        print(f"✅ LLM evaluation completed")
        return evaluation
        
    except Exception as e:
        print(f"❌ Error getting LLM evaluation: {e}")
        return None

def run_llm_enrichment(applicant_record_id: str):
    """
    Runs LLM enrichment for an applicant and updates their record with the results.
    """
    try:
        print(f"🧠 Starting LLM enrichment for applicant {applicant_record_id}...")
        
        # Get the applicant's compressed JSON
        applicant_record = applicants_table.get(applicant_record_id)
        compressed_json_str = applicant_record['fields'].get('Compressed JSON')
        
        if not compressed_json_str:
            print(f"❌ No compressed JSON found for applicant {applicant_record_id}")
            return
        
        # Parse the compressed JSON
        try:
            compressed_json = json.loads(compressed_json_str)
        except json.JSONDecodeError:
            print(f"❌ Invalid JSON format for applicant {applicant_record_id}")
            return
        
        # Get LLM evaluation
        evaluation = get_llm_evaluation(compressed_json)
        
        if evaluation:
            # Update the applicant record with LLM results
            update_payload = {
                "LLM Summary": evaluation.get('summary', ''),
                "LLM Score": evaluation.get('score', 0),
                "LLM Issues": evaluation.get('issues', ''),
                "LLM Follow Ups": evaluation.get('follow_ups', '')
            }
            
            applicants_table.update(applicant_record_id, update_payload)
            print(f"✅ LLM enrichment completed for applicant {applicant_record_id}")
            print(f"   📊 Score: {evaluation.get('score', 'N/A')}/10")
            print(f"   📝 Summary: {evaluation.get('summary', 'N/A')[:100]}...")
        else:
            print(f"❌ Failed to get LLM evaluation for applicant {applicant_record_id}")
        
    except Exception as e:
        print(f"❌ Error running LLM enrichment for applicant {applicant_record_id}: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    # Find records marked 'Ready for Processing'
    records_to_process = applicants_table.all(
        formula="AND({Ready for Processing}=1, OR({Compressed JSON}='', {LLM Summary}=''))"
    )
    for record in records_to_process:
        print(f"--- Processing Applicant: {record['id']} ---")

        # STAGE 1: Compress the data
        compressed_json = compress_applicant_data(record['id'])

        # STAGE 2 & 3: If compression was successful, evaluate and enrich
        if compressed_json:
            # We need the full record to get rollup fields
            applicant_record = applicants_table.get(record['id'])

            # --- STAGE 2: SHORTLIST EVALUATION ---
            total_exp = applicant_record['fields'].get('Total Experience (yrs)', 0)
            evaluate_shortlist_criteria(record['id'], compressed_json, total_exp)

            # --- STAGE 3: LLM ENRICHMENT ---
            run_llm_enrichment(record['id'])