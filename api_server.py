"""
AI Readiness Landing Page - API Server
Handles form submissions and Resend integration for:
1. Adding contacts to Resend audience
2. Triggering welcome email sequence

Run: python api_server.py
"""

import os
import sys
import json
import resend
from pathlib import Path
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
from dotenv import load_dotenv

# Load environment variables
load_dotenv(Path(__file__).parent / '.env')

# Resend configuration
resend.api_key = os.environ.get('RESEND_API_KEY')
FROM_EMAIL = "Callum <callum@callumknox.com>"
AUDIENCE_ID = None  # Will be set after creating/finding audience

# Store audience info
STATE_FILE = Path(__file__).parent / "resend_state.json"


def load_state():
    """Load Resend state (audience IDs, etc.)"""
    if STATE_FILE.exists():
        with open(STATE_FILE, 'r') as f:
            return json.load(f)
    return {}


def save_state(state):
    """Save Resend state"""
    with open(STATE_FILE, 'w') as f:
        json.dump(state, f, indent=2)


def get_or_create_audience():
    """Get or create the AI Readiness audience in Resend"""
    global AUDIENCE_ID
    
    state = load_state()
    
    # Check if we already have an audience ID stored
    if state.get('ai_readiness_audience_id'):
        AUDIENCE_ID = state['ai_readiness_audience_id']
        return AUDIENCE_ID
    
    try:
        # List existing audiences
        audiences = resend.Audiences.list()
        
        # Check if audience already exists
        for audience in audiences.get('data', []):
            if audience.get('name') == 'AI Readiness Leads':
                AUDIENCE_ID = audience['id']
                state['ai_readiness_audience_id'] = AUDIENCE_ID
                save_state(state)
                print(f"Found existing audience: {AUDIENCE_ID}")
                return AUDIENCE_ID
        
        # Create new audience
        audience = resend.Audiences.create({
            "name": "AI Readiness Leads"
        })
        AUDIENCE_ID = audience['id']
        state['ai_readiness_audience_id'] = AUDIENCE_ID
        save_state(state)
        print(f"Created new audience: {AUDIENCE_ID}")
        return AUDIENCE_ID
        
    except Exception as e:
        print(f"Error with audience: {e}")
        return None


def add_contact_to_audience(email, first_name=None, last_name=None):
    """Add a contact to the AI Readiness audience"""
    audience_id = get_or_create_audience()
    if not audience_id:
        return False
    
    try:
        contact = resend.Contacts.create({
            "email": email,
            "first_name": first_name or "",
            "last_name": last_name or "",
            "audience_id": audience_id,
            "unsubscribed": False
        })
        print(f"Added contact: {email} -> {contact.get('id')}")
        return True
    except Exception as e:
        print(f"Error adding contact: {e}")
        # Contact might already exist, which is fine
        return True


def send_welcome_email(to_email, first_name):
    """Send welcome email immediately after signup"""
    try:
        email = resend.Emails.send({
            "from": FROM_EMAIL,
            "to": [to_email],
            "subject": "🎯 Your AI Readiness Assessment is Ready",
            "html": get_welcome_email_html(first_name),
            "text": get_welcome_email_text(first_name)
        })
        print(f"Sent welcome email: {email.get('id')}")
        return True
    except Exception as e:
        print(f"Error sending welcome email: {e}")
        return False


def get_welcome_email_html(first_name):
    """HTML version of welcome email"""
    name = first_name or "there"
    return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Your AI Readiness Assessment</title>
</head>
<body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background-color: #f4f4f5;">
    <table width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color: #f4f4f5; padding: 40px 20px;">
        <tr>
            <td align="center">
                <table width="600" cellpadding="0" cellspacing="0" border="0" style="background-color: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);">
                    <tr>
                        <td style="background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); padding: 40px; text-align: center;">
                            <h1 style="color: #ffffff; margin: 0; font-size: 28px; font-weight: 800;">AI Readiness Scorecard</h1>
                            <p style="color: #e94560; margin: 10px 0 0 0; font-size: 14px; text-transform: uppercase; letter-spacing: 0.1em;">Free Assessment</p>
                        </td>
                    </tr>
                    <tr>
                        <td style="padding: 40px;">
                            <p style="font-size: 18px; color: #1a1a2e; margin-bottom: 20px;">Hi {name},</p>
                            
                            <p style="font-size: 16px; color: #4b5563; line-height: 1.6; margin-bottom: 20px;">
                                Thanks for requesting your AI Readiness Assessment. You're about to discover exactly where your organisation stands and what steps to take next.
                            </p>
                            
                            <div style="text-align: center; margin: 30px 0;">
                                <a href="https://share.streamlit.io/cknox73/ai-readiness-scorecard" 
                                   style="display: inline-block; background: linear-gradient(135deg, #e94560 0%, #c73e54 100%); color: #ffffff; text-decoration: none; padding: 16px 32px; border-radius: 8px; font-weight: 600; font-size: 16px;">
                                    Start Your Assessment →
                                </a>
                            </div>
                            
                            <p style="font-size: 14px; color: #6b7280; line-height: 1.6;">
                                The assessment takes about 5 minutes. You'll get a personalised score across 5 key dimensions of AI readiness, plus specific recommendations for your situation.
                            </p>
                            
                            <hr style="border: none; border-top: 1px solid #e5e7eb; margin: 30px 0;">
                            
                            <p style="font-size: 14px; color: #9ca3af; margin: 0;">
                                Questions? Reply to this email — I read every one.<br>
                                — Callum
                            </p>
                        </td>
                    </tr>
                </table>
                <p style="font-size: 12px; color: #9ca3af; margin-top: 20px; text-align: center;">
                    You're receiving this because you signed up for the AI Readiness Scorecard at callumknox.com
                </p>
            </td>
        </tr>
    </table>
</body>
</html>"""


def get_welcome_email_text(first_name):
    """Plain text version of welcome email"""
    name = first_name or "there"
    return f"""Hi {name},

Thanks for requesting your AI Readiness Assessment. You're about to discover exactly where your organisation stands and what steps to take next.

START YOUR ASSESSMENT:
https://share.streamlit.io/cknox73/ai-readiness-scorecard

The assessment takes about 5 minutes. You'll get a personalised score across 5 key dimensions of AI readiness, plus specific recommendations for your situation.

Questions? Reply to this email — I read every one.

— Callum

---
You're receiving this because you signed up for the AI Readiness Scorecard at callumknox.com
"""


class RequestHandler(BaseHTTPRequestHandler):
    """HTTP request handler for API endpoints"""
    
    def do_OPTIONS(self):
        """Handle CORS preflight"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_POST(self):
        """Handle POST requests"""
        if self.path == '/subscribe':
            self.handle_subscribe()
        else:
            self.send_error(404)
    
    def handle_subscribe(self):
        """Handle subscription request"""
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(post_data.decode('utf-8'))
            email = data.get('email', '').strip().lower()
            name = data.get('name', '').strip()
            
            if not email:
                self.send_error_response(400, 'Email is required')
                return
            
            # Parse first/last name
            name_parts = name.split(maxsplit=1)
            first_name = name_parts[0] if name_parts else None
            last_name = name_parts[1] if len(name_parts) > 1 else None
            
            # Add to Resend audience
            if add_contact_to_audience(email, first_name, last_name):
                # Send welcome email immediately
                send_welcome_email(email, first_name)
                
                self.send_json_response(200, {
                    'success': True,
                    'message': 'Subscribed successfully'
                })
            else:
                self.send_error_response(500, 'Failed to add contact')
                
        except json.JSONDecodeError:
            self.send_error_response(400, 'Invalid JSON')
        except Exception as e:
            print(f"Error handling subscription: {e}")
            self.send_error_response(500, 'Internal server error')
    
    def send_json_response(self, status_code, data):
        """Send JSON response with CORS headers"""
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def send_error_response(self, status_code, message):
        """Send error JSON response"""
        self.send_json_response(status_code, {'error': message})
    
    def log_message(self, format, *args):
        """Custom logging"""
        print(f"[{datetime.now().isoformat()}] {format % args}")


def run_server(port=8000):
    """Run the API server"""
    # Initialize audience on startup
    audience_id = get_or_create_audience()
    if audience_id:
        print(f"✓ Using Resend audience: {audience_id}")
    else:
        print("⚠ Warning: Could not get/create Resend audience")
    
    server_address = ('', port)
    httpd = HTTPServer(server_address, RequestHandler)
    print(f"\n🚀 API Server running at http://localhost:{port}")
    print(f"   POST /subscribe - Add contact and send welcome email")
    print(f"\nPress Ctrl+C to stop\n")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\nShutting down...")
        httpd.shutdown()


if __name__ == '__main__':
    run_server()
