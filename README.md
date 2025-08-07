# Mini Mercor Interview - AI-Powered Candidate Evaluation System

## Project Overview

This project is a comprehensive, AI-powered candidate evaluation and shortlisting automation system built for Mini Mercor. It transforms the traditional manual candidate screening process into an intelligent, automated pipeline that compresses candidate data, evaluates qualifications against business criteria, and enriches insights using artificial intelligence.

## 🎯 What This System Does

The system automates the entire candidate evaluation workflow:

1. **Data Consolidation**: Gathers candidate information from multiple linked Airtable tables
2. **Intelligent Compression**: Converts scattered data into structured JSON format
3. **Automated Evaluation**: Applies business rules to assess candidate fit
4. **AI-Powered Analysis**: Uses OpenAI's GPT to provide human-like candidate insights
5. **Smart Shortlisting**: Automatically identifies and ranks qualified candidates
6. **Data Management**: Provides bidirectional data flow (compress/decompress)

## 🏗️ System Architecture

### Core Components

- **Data Pipeline**: Multi-stage processing from raw data to AI insights
- **Rule Engine**: Configurable business logic for candidate evaluation
- **AI Integration**: OpenAI GPT-3.5 for intelligent candidate analysis
- **Airtable Integration**: Seamless connection with existing Airtable workflows
- **Error Handling**: Robust error recovery and rate limiting

### Technology Stack

- **Python 3.9+**: Core automation and data processing
- **pyairtable**: Official Airtable API integration
- **OpenAI API**: GPT-3.5 for candidate analysis
- **Requests**: HTTP client for API communications
- **JSON**: Data serialization and storage
- **Environment Variables**: Secure configuration management

## 📁 Project Structure

```
airtable-automation/
├── compress.py              # Main automation pipeline
├── decompress.py            # Reverse data compression
├── recreate_test_data.py    # Test data recreation utility
├── test_data_and_results.md # Comprehensive test documentation
├── README.md               # This documentation
├── .env                    # Environment configuration
├── venv/                   # Python virtual environment
└── test_data_records.txt   # Test data reference
```

## 🔧 Core Features

### 1. Intelligent Data Compression (`compress.py`)

**Purpose**: Consolidates candidate data from multiple Airtable tables into a single, structured format.

**Process**:
- Fetches data from Personal Details, Work Experience, and Salary Preferences tables
- Links related records using Airtable's relationship fields
- Compresses into standardized JSON format
- Stores compressed data back to Applicants table

**Benefits**:
- Eliminates data silos
- Enables efficient processing
- Maintains data relationships
- Provides audit trail

### 2. Automated Shortlisting Engine

**Purpose**: Evaluates candidates against configurable business criteria.

**Evaluation Criteria**:
- **Tier-1 Company Experience**: Google, Meta, OpenAI, Amazon, Microsoft, Apple, Netflix
- **Experience Requirements**: Minimum 4+ years total experience
- **Rate Constraints**: Maximum $100/hr USD
- **Availability**: Minimum 20+ hours/week
- **Location**: US, Canada, UK, Germany, or India

**Output**:
- Automatic shortlist/reject decisions
- Detailed reasoning for each criterion
- Creation of Shortlisted Leads records
- Status updates in Applicants table

### 3. AI-Powered Candidate Analysis

**Purpose**: Provides human-like insights and evaluation using OpenAI's GPT-3.5.

**Analysis Components**:
- **Summary**: 2-3 sentence candidate background overview
- **Score**: Numerical rating (1-10) based on overall fit
- **Issues**: Identified concerns or red flags
- **Follow-ups**: Specific questions for further exploration

**AI Capabilities**:
- Technical skills assessment
- Cultural fit evaluation
- Communication quality analysis
- Career progression insights
- Risk identification

### 4. Bidirectional Data Management (`decompress.py`)

**Purpose**: Reverses the compression process to restore data to individual tables.

**Use Cases**:
- Data recovery and backup
- Manual review and editing
- System troubleshooting
- Data migration scenarios

## 🚀 How It Works

### The Three-Stage Pipeline

#### Stage 1: Data Compression
```
Airtable Tables → Data Extraction → JSON Compression → Storage
```

#### Stage 2: Automated Evaluation
```
Compressed Data → Rule Engine → Criteria Check → Shortlist Decision
```

#### Stage 3: AI Enrichment
```
Candidate Data → OpenAI GPT → AI Analysis → Insights Storage
```

### Processing Flow

1. **Trigger**: Candidate marked as "Ready for Processing"
2. **Compression**: Data gathered and compressed into JSON
3. **Evaluation**: Business rules applied to assess fit
4. **Shortlisting**: Qualified candidates moved to Shortlisted Leads
5. **AI Analysis**: GPT provides detailed insights and scoring
6. **Results**: All findings stored back to Airtable

## 📊 Data Model

### Airtable Tables

#### Applicants (Main Table)
- **Primary Key**: Record ID
- **Key Fields**:
  - `Ready for Processing` (checkbox) - Triggers automation
  - `Compressed JSON` (multiline text) - Stores compressed data
  - `Shortlist Status` (formula) - Shows shortlist status
  - `Total Experience (yrs)` (rollup) - Calculated experience
  - `LLM Summary` (multiline text) - AI-generated candidate summary
  - `LLM Score` (number) - AI-generated score (1-10)
  - `LLM Issues` (multiline text) - AI-identified concerns
  - `LLM Follow Ups` (multiline text) - AI-suggested follow-up questions

#### Personal Details
- **Fields**: Full Name, Email, Location, LinkedIn
- **Relationship**: One-to-one with Applicants

#### Work Experience
- **Fields**: Company, Title, Start Date, End Date, Technologies
- **Relationship**: One-to-many with Applicants

#### Salary Preferences
- **Fields**: Preferred Rate, Currency, Availability (hrs/wk)
- **Relationship**: One-to-one with Applicants

#### Shortlisted Leads
- **Fields**: Applicant Link, Compressed JSON, Score Reason
- **Purpose**: Stores qualified candidates for further review

## ⚙️ Configuration

### Environment Variables (`.env`)
```bash
AIRTABLE_API_KEY=your_airtable_api_key
AIRTABLE_BASE_ID=your_base_id
LLM_API_KEY=your_openai_api_key
```

### Shortlisting Criteria (Configurable in `compress.py`)
```python
TIER_1_COMPANIES = {"google", "meta", "openai", "amazon", "microsoft", "apple", "netflix"}
MAX_RATE_USD = 100
MIN_AVAILABILITY_HRS = 20
ALLOWED_LOCATIONS = {"us", "canada", "uk", "germany", "india"}
```

## 🧪 Testing & Validation

### Test Data
- **10 Complete Candidate Records**: Created with realistic data
- **Varied Profiles**: Different experience levels, companies, rates, locations
- **Edge Cases**: Candidates that meet/don't meet criteria
- **Comprehensive Coverage**: All fields populated and tested

### Validation Results
- **✅ 100% Success Rate**: All test candidates processed successfully
- **✅ Data Integrity**: All relationships maintained correctly
- **✅ Error Handling**: Robust handling of edge cases
- **✅ Performance**: ~4 seconds per candidate (without LLM), ~10-15 seconds with LLM

### Test Scenarios
1. **Perfect Candidates**: Meet all criteria
2. **Partial Matches**: Meet some but not all criteria
3. **Rejected Candidates**: Don't meet minimum requirements
4. **Edge Cases**: Boundary conditions and invalid data

## 🔄 Usage Workflows

### Production Use
```bash
# Process all candidates marked as "Ready for Processing"
python compress.py

# Decompress data for manual review
python decompress.py
```

### Development & Testing
```bash
# Recreate test data
python recreate_test_data.py

# Check system status
python -c "from compress import applicants_table; print('System ready')"
```

### Data Management
```bash
# Clear processed data for re-testing
python -c "from compress import applicants_table; applicants_table.update('record_id', {'Compressed JSON': '', 'LLM Summary': ''})"
```

## 🛡️ Error Handling & Reliability

### Rate Limiting
- **OpenAI API**: Automatic retry with exponential backoff
- **Airtable API**: Built-in rate limiting and error recovery
- **Network Issues**: Timeout handling and connection retries

### Data Validation
- **Field Validation**: Checks for required fields and data types
- **JSON Parsing**: Robust handling of malformed data
- **Relationship Validation**: Ensures linked records exist

### Error Recovery
- **Graceful Degradation**: Continues processing other candidates if one fails
- **Detailed Logging**: Comprehensive error messages and stack traces
- **State Management**: Maintains processing state across failures

## 📈 Performance & Scalability

### Current Performance
- **Processing Speed**: ~4 seconds per candidate (compression + evaluation)
- **AI Analysis**: ~10-15 seconds per candidate (including API calls)
- **Batch Processing**: Handles multiple candidates sequentially
- **Memory Usage**: Efficient JSON handling and data structures

### Scalability Considerations
- **Rate Limits**: OpenAI API limits (requests per minute)
- **Airtable Limits**: API rate limits and record limits
- **Batch Size**: Configurable processing batch sizes
- **Parallel Processing**: Potential for concurrent candidate processing

## 🔮 Future Enhancements

### Planned Improvements
1. **Batch Processing**: Process multiple candidates simultaneously
2. **Criteria Customization**: Environment variable configuration
3. **Advanced Logging**: Detailed audit trails and monitoring
4. **Performance Monitoring**: Real-time processing metrics
5. **Web Interface**: Dashboard for monitoring and control

### Potential Features
1. **Multi-Model AI**: Integration with different AI models
2. **Custom Scoring**: Configurable scoring algorithms
3. **Interview Scheduling**: Automated interview coordination
4. **Email Notifications**: Status updates and alerts
5. **Data Analytics**: Processing statistics and insights

## 🚨 Troubleshooting

### Common Issues
1. **Field Name Errors**: Ensure field names match exactly in Airtable
2. **API Permissions**: Verify API keys have write access to all tables
3. **Computed Fields**: Don't attempt to update formula/rollup fields
4. **Rate Limits**: Handle OpenAI API rate limiting gracefully

### Debugging Steps
1. **Check Environment**: Verify all API keys are set correctly
2. **Validate Data**: Ensure candidate data is complete and linked
3. **Review Logs**: Check console output for detailed error messages
4. **Test Connectivity**: Verify API access to both Airtable and OpenAI

## 📞 Support & Maintenance

### Documentation
- **Test Documentation**: `test_data_and_results.md` - Comprehensive test results
- **Code Comments**: Detailed inline documentation
- **Error Messages**: Clear, actionable error descriptions

### Maintenance
- **Regular Updates**: Keep dependencies and API versions current
- **Monitoring**: Track processing success rates and performance
- **Backup**: Regular data backups and system snapshots

## 🎉 Success Metrics

### System Validation
- **✅ 31 Total Candidates**: Successfully processed in Airtable
- **✅ 10 Complete Test Records**: All fields populated and tested
- **✅ 100% Processing Success**: All candidates processed without errors
- **✅ AI Integration**: OpenAI GPT successfully analyzing candidates
- **✅ Shortlisting Logic**: Business rules correctly applied

### Business Impact
- **Time Savings**: Automated evaluation reduces manual review time
- **Consistency**: Standardized evaluation across all candidates
- **Quality**: AI-powered insights improve decision making
- **Scalability**: System can handle growing candidate volumes

---

**Status**: ✅ Production Ready  
**Last Updated**: August 2025  
**Version**: 1.0.0 