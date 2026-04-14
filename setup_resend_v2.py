"""
FORGE-005: Resend Audience & Email Sequence Setup - v2
Creates the AI Readiness audience and 3-email nurture sequence in Resend.
"""
import os, sys, json, resend
from pathlib import Path
from dotenv import load_dotenv

# Load Resend API key
load_dotenv('C:/Users/cknox/.openclaw/workspace/review_responder/.env')
resend.api_key = os.environ.get('RESEND_API_KEY')

print('=== FORGE-005: Setting up Resend Audience ===')

AUDIENCE_ID = 'eb34c09b-62bf-4bcd-b9f2-ef40522c151e'  # Created in v1

# Save state with audience ID
state = {'ai_readiness_audience_id': AUDIENCE_ID}
state_file = Path('C:/Users/cknox/.openclaw/workspace/ai-readiness-funnel/resend_state.json')
state_file.write_text(json.dumps(state, indent=2))
print(f'Audience ID: {AUDIENCE_ID}')

print('\n=== Testing: Adding a test contact ===')
try:
    # Add a test contact to the audience
    contact = resend.Contacts.create({
        'email': 'test@example.com',
        'first_name': 'Test',
        'last_name': 'User',
        'audience_id': AUDIENCE_ID,
        'unsubscribed': False
    })
    print(f'Contact created: {contact}')
except Exception as e:
    print(f'Contact creation result: {e}')

print('\n=== Testing: Send welcome email to test contact ===')
try:
    welcome_html = '''<!DOCTYPE html>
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
<p style="font-size:18px;color:#1a1a2e;margin-bottom:20px;">Hi Test,</p>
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

    welcome_email = resend.Emails.send({
        'from': 'Callum <callum@callumknox.com>',
        'to': ['test@example.com'],
        'subject': 'Your AI Readiness Assessment is Ready',
        'html': welcome_html,
    })
    print(f'Welcome email sent! ID: {welcome_email["id"]}')
except Exception as e:
    print(f'Welcome email error: {e}')
    import traceback
    traceback.print_exc()

print('\n=== Resend Setup Summary ===')
print(f'Audience ID: {AUDIENCE_ID}')
print('Workflow: form submit -> POST to api_server.py -> add to audience + send welcome email')
print('Day 3 and Day 7 emails: can be sent via cron or manual trigger')
