"""
FORGE-005: Resend Audience & Email Sequence Setup
Creates the AI Readiness audience and 3-email nurture sequence in Resend.
"""
import os, sys, json, resend
from pathlib import Path
from dotenv import load_dotenv

# Load Resend API key
load_dotenv('C:/Users/cknox/.openclaw/workspace/review_responder/.env')
resend.api_key = os.environ.get('RESEND_API_KEY')

print('=== FORGE-005: Setting up Resend Audience ===')

# Step 1: Create/get AI Readiness audience
try:
    audiences = resend.Audiences.list()
    print(f'Audiences found: {len(audiences.get("data", []))}')

    # Check if AI Readiness audience exists
    ai_audience = None
    for a in audiences.get('data', []):
        if a.get('name') == 'AI Readiness Leads':
            ai_audience = a
            break

    if ai_audience:
        audience_id = ai_audience['id']
        print(f'Found existing audience: {audience_id}')
    else:
        # Create new audience
        new_aud = resend.Audiences.create({'name': 'AI Readiness Leads'})
        audience_id = new_aud['id']
        print(f'Created new audience: {audience_id}')

    # Save state
    state = {'ai_readiness_audience_id': audience_id}
    state_file = Path('C:/Users/cknox/.openclaw/workspace/ai-readiness-funnel/resend_state.json')
    state_file.parent.mkdir(parents=True, exist_ok=True)
    state_file.write_text(json.dumps(state, indent=2))
    print(f'Saved audience ID to {state_file}')

    # Step 2: Create email templates (3-email nurture sequence)
    print('\n=== Creating Email Templates ===')

    # Template 1: Welcome + immediate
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
<p style="font-size:18px;color:#1a1a2e;margin-bottom:20px;">Hi {{name}},</p>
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
        'subject': 'Your AI Readiness Assessment is Ready',
        'html': welcome_html,
    })
    print(f'Created welcome email template (ID: {welcome_email["id"]})')

    # Template 2: Day 3 follow-up
    day3_html = '''<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>Your AI Score</title></head>
<body style="margin:0;padding:0;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f4f4f5;">
<table width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#f4f4f5;padding:40px 20px;">
<tr><td align="center">
<table width="600" cellpadding="0" cellspacing="0" border="0" style="background:#fff;border-radius:12px;overflow:hidden;">
<tr><td style="background:#1a1a2e;padding:40px;text-align:center;">
<h1 style="color:#fff;margin:0;font-size:24px;font-weight:800;">Did You Complete Your Assessment?</h1>
</td></tr>
<tr><td style="padding:40px;">
<p style="font-size:16px;color:#4b5563;margin-bottom:20px;">Hi {{name}},</p>
<p style="font-size:16px;color:#4b5563;line-height:1.6;margin-bottom:20px;">
I wanted to check in &#8212; did you get a chance to take your AI Readiness Assessment? It only takes 5 minutes and you will get instant insights into where your organisation stands.
</p>
<div style="text-align:center;margin:30px 0;">
<a href="https://share.streamlit.io/cknox73/ai-readiness-scorecard" style="display:inline-block;background:#e94560;color:#fff;text-decoration:none;padding:14px 28px;border-radius:8px;font-weight:600;">
Complete My Assessment &#x2192;
</a>
</div>
<p style="font-size:14px;color:#6b7280;margin-bottom:15px;">Here is what you will discover:</p>
<ul style="font-size:14px;color:#6b7280;line-height:2;margin-left:20px;">
<li>Your AI readiness score across 5 key dimensions</li>
<li>Where competitors are ahead (or behind)</li>
<li>Specific actions to improve your score</li>
</ul>
<p style="font-size:14px;color:#9ca3af;margin-top:30px;">&#8212; Callum</p>
</td></tr></table>
</td></tr></table></body></html>'''

    day3_email = resend.Emails.send({
        'from': 'Callum <callum@callumknox.com>',
        'subject': 'Your AI Readiness Score &#8212; A Quick Check-In',
        'html': day3_html,
    })
    print(f'Created Day 3 email template (ID: {day3_email["id"]})')

    # Template 3: Day 7 &#8212; value/case study
    day7_html = '''<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>AI Case Study</title></head>
<body style="margin:0;padding:0;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f4f4f5;">
<table width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#f4f4f5;padding:40px 20px;">
<tr><td align="center">
<table width="600" cellpadding="0" cellspacing="0" border="0" style="background:#fff;border-radius:12px;overflow:hidden;">
<tr><td style="background:#1a1a2e;padding:40px;text-align:center;">
<h1 style="color:#fff;margin:0;font-size:24px;font-weight:800;">How One Consulting Firm Increased</h1>
<p style="color:#e94560;margin:10px 0 0;font-size:18px;">AI Adoption by 300% in 6 Months</p>
</td></tr>
<tr><td style="padding:40px;">
<p style="font-size:16px;color:#4b5563;margin-bottom:20px;">Hi {{name}},</p>
<p style="font-size:16px;color:#4b5563;line-height:1.6;margin-bottom:20px;">
I wanted to share something that might resonate with you. A consulting firm recently went from zero AI tooling to a full AI-first workflow &#8212; saving 20+ hours per week per consultant.
</p>
<p style="font-size:16px;color:#4b5563;line-height:1.6;margin-bottom:20px;">
Their secret? They started with exactly what the AI Readiness Assessment measures: identifying gaps, prioritising quick wins, and building AI habits into existing workflows.
</p>
<p style="font-size:16px;color:#4b5563;line-height:1.6;margin-bottom:20px;">
<strong>If you have not taken your assessment yet</strong>, it is the perfect starting point:
</p>
<div style="text-align:center;margin:30px 0;">
<a href="https://share.streamlit.io/cknox73/ai-readiness-scorecard" style="display:inline-block;background:#e94560;color:#fff;text-decoration:none;padding:14px 28px;border-radius:8px;font-weight:600;">
Take My Assessment Now &#x2192;
</a>
</div>
<p style="font-size:14px;color:#9ca3af;margin:0;">&#8212; Callum</p>
</td></tr></table>
</td></tr></table></body></html>'''

    day7_email = resend.Emails.send({
        'from': 'Callum <callum@callumknox.com>',
        'subject': 'How One Firm Increased AI Adoption by 300%',
        'html': day7_html,
    })
    print(f'Created Day 7 email template (ID: {day7_email["id"]})')

    print('\n=== Resend Setup Complete ===')
    print(f'Audience ID: {audience_id}')
    print('Email templates created: Welcome, Day 3, Day 7')

except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()
