"""
FORGE-005: API endpoint for landing page form submissions
FastAPI server that:
1. Receives form POST from landing page
2. Adds contact to Resend AI Readiness audience
3. Sends welcome email immediately
4. (Day 3/Day 7 emails handled by external cron)

Run: uvicorn subscribe_api:app --host 0.0.0.0 --port 8000
Or deploy to Vercel/Render.
"""
import os, json, resend
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from dotenv import load_dotenv

# Load Resend API key
load_dotenv('C:/Users/cknox/.openclaw/workspace/review_responder/.env')
resend.api_key = os.environ.get('RESEND_API_KEY')

AUDIENCE_ID = 'eb34c09b-62bf-4bcd-b9f2-ef40522c151e'
FROM_EMAIL = 'Callum <callum@callumknox.com>'

app = FastAPI()
app.add_middleware(
    CORSMiddleware, allow_origins=['*'], allow_methods=['POST', 'OPTIONS'], allow_headers=['Content-Type']
)

class SubscribeRequest(BaseModel):
    name: str
    email: EmailStr
    source: str = 'ai-readiness-landing'

@app.get('/health')
def health():
    return {'status': 'ok', 'audience_id': AUDIENCE_ID}

@app.post('/subscribe')
def subscribe(data: SubscribeRequest):
    """Handle landing page form submission"""
    try:
        # Parse name
        name_parts = data.name.strip().split(maxsplit=1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else None
        
        # Add to Resend audience
        contact = resend.Contacts.create({
            'email': data.email,
            'first_name': first_name,
            'last_name': last_name,
            'audience_id': AUDIENCE_ID,
            'unsubscribed': False
        })
        
        # Send welcome email immediately
        welcome_html = f'''<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>AI Readiness Assessment</title></head>
<body style="margin:0;padding:0;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f4f4f5;">
<table width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#f4f4f5;padding:40px 20px;">
<tr><td align="center">
<table width="600" cellpadding="0" cellspacing="0" border="0" style="background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 4px 6px -1px rgba(0,0,0,0.1);">
<tr><td style="background:linear-gradient(135deg,#1a1a2e 0%,#16213e 100%);padding:40px;text-align:center;">
<h1 style="color:#fff;margin:0;font-size:28px;font-weight:800;">AI Readiness Scorecard</h1>
<p style="color:#e94560;margin:10px 0 0;font-size:14px;text-transform:uppercase;letter-spacing:0.1em;">Your Assessment Awaits</p>
</td></tr>
<tr><td style="padding:40px;">
<p style="font-size:18px;color:#1a1a2e;margin-bottom:20px;">Hi {first_name},</p>
<p style="font-size:16px;color:#4b5563;line-height:1.6;margin-bottom:20px;">
Thanks for requesting your AI Readiness Assessment. You are about to discover exactly where your organisation stands on AI adoption.
</p>
<div style="text-align:center;margin:30px 0;">
<a href="https://share.streamlit.io/cknox73/ai-readiness-scorecard" style="display:inline-block;background:linear-gradient(135deg,#e94560 0%,#c73e54 100%);color:#fff;text-decoration:none;padding:16px 32px;border-radius:8px;font-weight:600;font-size:16px;">
Start Your Assessment &#x2192;
</a>
</div>
<p style="font-size:14px;color:#6b7280;line-height:1.6;">
The assessment takes about 5 minutes. You will get a personalised score across 5 key dimensions of AI readiness.
</p>
<hr style="border:none;border-top:1px solid #e5e7eb;margin:30px 0;">
<p style="font-size:14px;color:#9ca3af;margin:0;">Questions? Reply anytime.<br>&#8212; Callum</p>
</td></tr></table>
<p style="font-size:12px;color:#9ca3af;margin-top:20px;text-align:center;">callumknox.com/ai-readiness</p>
</td></tr></table></body></html>'''
        
        email_result = resend.Emails.send({
            'from': FROM_EMAIL,
            'to': [data.email],
            'subject': 'Your AI Readiness Assessment is Ready',
            'html': welcome_html,
        })
        
        return {
            'success': True,
            'contact_id': contact.get('id'),
            'email_id': email_result.get('id')
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# For local testing
if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=8000)
