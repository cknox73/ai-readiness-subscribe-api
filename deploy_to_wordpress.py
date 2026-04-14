"""
FORGE-005: Deploy AI Readiness landing page to WordPress
Publishes the landing page at callumknox.com/ai-readiness
"""
import base64, json, requests
from pathlib import Path

# WordPress credentials
WP_USER = "knoxc101@gmail.com"
WP_PASS = "vxdq PsdS 66rJ 9zC8 Sx9q PHjG"
WP_URL = "https://callumknox.com"
token = base64.b64encode(f"{WP_USER}:{WP_PASS}".encode()).decode()
headers = {'Authorization': f'Basic {token}', 'Content-Type': 'application/json'}

# Read the landing page HTML
landing_html_path = Path('C:/Users/cknox/.openclaw/workspace/ai-readiness-funnel/index.html')
landing_html = landing_html_path.read_text(encoding='utf-8')

# Create the page content - wrap HTML in WordPress block editor format
page_content = f'''<!-- wp:html -->
{landing_html}
<!-- /wp:html -->'''

# Check if page already exists
existing = requests.get(
    f"{WP_URL}/wp-json/wp/v2/pages?slug=ai-readiness",
    headers=headers
)

page_id = None
if existing.status_code == 200 and existing.json():
    page_id = existing.json()[0]['id']
    print(f"Page already exists with ID: {page_id}")

# Prepare page data
page_data = {
    'title': 'AI Readiness Scorecard',
    'slug': 'ai-readiness',
    'status': 'publish',
    'content': page_content,
    'template': '',
}

# Create or update the page
if page_id:
    # Update existing page
    response = requests.post(
        f"{WP_URL}/wp-json/wp/v2/pages/{page_id}",
        headers=headers,
        json=page_data
    )
else:
    # Create new page
    response = requests.post(
        f"{WP_URL}/wp-json/wp/v2/pages",
        headers=headers,
        json=page_data
    )

if response.status_code in (200, 201):
    result = response.json()
    page_url = result.get('link', f"{WP_URL}/ai-readiness")
    print(f"SUCCESS: Landing page published!")
    print(f"URL: {page_url}")
    print(f"Page ID: {result.get('id')}")
    
    # Save the published URL
    Path('C:/Users/cknox/.openclaw/workspace/ai-readiness-funnel/published_url.txt').write_text(page_url)
else:
    print(f"FAILED: {response.status_code} - {response.text[:500]}")
