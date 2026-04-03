#!/usr/bin/env python3
"""
Taleemabad Strategic Intelligence Processor
Processes Fathom transcripts flagged as #strategic and appends to weekly decision log
Runs automatically Friday 3 PM via Zapier webhook
"""

import os
import json
from datetime import datetime, timedelta
from pathlib import Path
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from google.apps import drive_v3
from google.docs import docs_v1
import re

# Configuration
FATHOM_TRANSCRIPTS_FOLDER_ID = "1MegEDP1RhB2qSeSnyHhZY8KZrq031IIQ"
MASTER_DOC_ID = "1XqcDHroZXCpMvDbSGwTBcYYuWCAG560_EJXwu9zR8jY"
ARCHIVE_FOLDER_NAME = "Processed"

# Topic detection keywords
TOPIC_KEYWORDS = {
    "evidence loops": ["loop 1", "loop 2", "loop 3", "observation", "feedback", "closure rate", "wrer"],
    "schema governance": ["schema", "validation", "slo", "instructional routine", "difficulty level", "fidelity"],
    "team development": ["epa", "entrustment", "capability", "development", "promotion", "mariam", "training"],
    "hiring": ["hiring", "instructional systems lead", "recruitment", "candidate", "interview", "role"],
    "regional scaling": ["regional", "scaling", "balochistan", "rawalpindi", "punjab", "deployment"],
    "deployment models": ["deployment", "self-service", "coaching", "government-led", "model"],
    "partner collaboration": ["cerp", "tcf", "partner", "user-generated content", "ugc"],
    "measurement/validation": ["measurement", "baseline", "validation", "data", "analysis", "metric"]
}

def authenticate_google():
    """Authenticate with Google APIs"""
    SCOPES = ['https://www.googleapis.com/auth/drive', 'https://www.googleapis.com/auth/documents']
    
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    
    return creds

def get_drive_service(creds):
    """Create Drive service"""
    return drive_v3.build('drive', 'v3', credentials=creds)

def get_docs_service(creds):
    """Create Docs service"""
    return docs_v1.build('docs', 'v2', credentials=creds)

def get_week_date_range():
    """Get current week's date range for the header"""
    today = datetime.now()
    monday = today - timedelta(days=today.weekday())
    friday = monday + timedelta(days=4)
    return f"{monday.strftime('%b %d')}-{friday.strftime('%d, %Y')}"

def detect_topics(text):
    """Auto-detect topics from transcript text"""
    detected = []
    text_lower = text.lower()
    
    for topic, keywords in TOPIC_KEYWORDS.items():
        if any(keyword in text_lower for keyword in keywords):
            detected.append(topic)
    
    return list(set(detected)) if detected else ["general"]

def extract_decisions(text):
    """
    Extract decisions, disagreements, and timelines from transcript
    Returns structured dict
    """
    decisions = []
    
    # Split on common decision markers
    sections = re.split(r'(decided|decision|action|next step|timeline|disagreement|pushed back)', text, flags=re.IGNORECASE)
    
    # Simple extraction - can be enhanced
    decision_dict = {
        "title": extract_title(text),
        "discussed": extract_summary(text),
        "decided": extract_decision_point(text),
        "disagreements": extract_disagreements(text),
        "timeline": extract_timeline(text),
        "topics": detect_topics(text)
    }
    
    return decision_dict

def extract_title(text):
    """Extract likely decision title from first substantive line"""
    lines = text.split('\n')
    for line in lines:
        line = line.strip()
        if line and len(line) > 10 and len(line) < 100:
            return line[:80]
    return "Decision from meeting"

def extract_summary(text):
    """Extract 1-2 sentence summary"""
    sentences = re.split(r'[.!?]+', text)
    summary = []
    for sent in sentences[:3]:
        if len(sent.strip()) > 20:
            summary.append(sent.strip())
    return " ".join(summary)[:200]

def extract_decision_point(text):
    """Extract the actual decision made"""
    # Look for patterns after "decided", "resolution", "will"
    patterns = [
        r'(?:decided|decision|resolved|will)[:\s]+([^.!?]{20,150})',
        r'(?:action item|next step)[:\s]+([^.!?]{20,150})',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    
    return "See full transcript for decision"

def extract_disagreements(text):
    """Extract any disagreements or pushback"""
    patterns = [
        r'(?:but|however|disagree|concerned|pushback|hesitant)[^.!?]{20,100}',
        r'(?:vs|alternative)[^.!?]{15,80}',
    ]
    
    disagreements = []
    for pattern in patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            disagreements.append(match.group(0).strip())
    
    return " | ".join(disagreements[:2]) if disagreements else "None"

def extract_timeline(text):
    """Extract timeline/when decision will have impact"""
    patterns = [
        r'(?:by|until|before|end of|week|month|quarter)[^.!?]{10,60}',
        r'(?:next|following)[^.!?]{10,50}',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(0).strip()
    
    return "TBD"

def get_files_from_folder(service, folder_id):
    """Get all files from a Google Drive folder"""
    query = f"'{folder_id}' in parents and trashed=false"
    results = service.files().list(
        q=query,
        pageSize=100,
        fields="files(id, name, mimeType)",
        orderBy="createdTime desc"
    ).execute()
    
    return results.get('files', [])

def read_file_content(service, file_id, mime_type):
    """Read content from a Drive file"""
    try:
        if 'text/plain' in mime_type or 'text/markdown' in mime_type:
            request = service.files().get_media(fileId=file_id)
            content = request.execute()
            return content.decode('utf-8')
        elif 'application/json' in mime_type:
            request = service.files().get_media(fileId=file_id)
            content = request.execute()
            data = json.loads(content.decode('utf-8'))
            # Assume transcript is in 'transcript' or 'text' field
            return data.get('transcript') or data.get('text') or str(data)
        else:
            return f"[File format not supported: {mime_type}]"
    except Exception as e:
        return f"[Error reading file: {str(e)}]"

def format_decision_entry(decision_dict, meeting_name=""):
    """Format a single decision for the doc"""
    topics_str = " | ".join(decision_dict['topics'])
    
    return f"""### Decision: {decision_dict['title']}
**Topic:** {topics_str}
**Meeting:** {meeting_name}
**Discussed:** {decision_dict['discussed']}
**Decided:** {decision_dict['decided']}
**Disagreements:** {decision_dict['disagreements']}
**Timeline to Impact:** {decision_dict['timeline']}

"""

def append_to_google_doc(service, doc_id, content):
    """Append content to a Google Doc"""
    requests = [
        {
            'insertText': {
                'text': content,
                'location': {'index': 1}
            }
        }
    ]
    
    service.documents().batchUpdate(
        documentId=doc_id,
        body={'requests': requests}
    ).execute()

def process_transcripts():
    """Main processing function"""
    print("🚀 Starting Taleemabad Strategic Intelligence Processor...")
    
    # Authenticate
    creds = authenticate_google()
    drive_service = get_drive_service(creds)
    docs_service = get_docs_service(creds)
    
    # Get transcripts from folder
    files = get_files_from_folder(drive_service, FATHOM_TRANSCRIPTS_FOLDER_ID)
    
    if not files:
        print("✅ No new transcripts to process")
        return
    
    print(f"📄 Found {len(files)} files to process")
    
    # Process each file
    decisions_list = []
    week_date = get_week_date_range()
    
    for file in files:
        print(f"   Processing: {file['name']}")
        
        content = read_file_content(drive_service, file['id'], file['mimeType'])
        decision = extract_decisions(content)
        decision['meeting_name'] = file['name'].replace('.txt', '').replace('.md', '').replace('.json', '')
        
        decisions_list.append(decision)
    
    # Sort by topic prominence
    decisions_list.sort(key=lambda x: len(x['topics']), reverse=True)
    
    # Build output
    output = f"\n\n## Week of {week_date}\n\n"
    output += "### 📍 TOP 3 DECISIONS THIS WEEK\n"
    
    for i, decision in enumerate(decisions_list[:3], 1):
        topics = " | ".join(decision['topics'])
        output += f"{i}. **{decision['title']}** — {topics}\n"
    
    output += "\n### 📋 FULL DECISIONS LOG\n"
    
    for decision in decisions_list:
        output += format_decision_entry(decision, decision['meeting_name'])
    
    # Append to master doc
    print(f"📝 Appending to master doc...")
    append_to_google_doc(docs_service, MASTER_DOC_ID, output)
    
    print(f"✅ Successfully processed {len(files)} transcripts")
    print(f"✅ Appended to master doc: {len(decisions_list)} decisions")
    
    return {
        "status": "success",
        "transcripts_processed": len(files),
        "decisions_extracted": len(decisions_list),
        "week": week_date
    }

if __name__ == "__main__":
    result = process_transcripts()
    print(json.dumps(result, indent=2))
