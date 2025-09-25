from flask import Flask, request, jsonify, send_file
import pandas as pd
from openai import OpenAI
import io
from datetime import datetime

app = Flask(__name__)

# Store offers, leads, and results in memory
offers = {}
leads = []
results = []

# Create OpenAI client (replace with your API key)
client = OpenAI(api_key='your-openai-api-key')  # Replace with your actual key

def calculate_rule_score(lead, offer):
    """Calculate score based on role, industry, and data completeness."""
    score = 0
    reasons = []

    # Role scoring: decision maker (+20), influencer (+10)
    role = lead.get('role', '').lower()
    if 'ceo' in role or 'cto' in role or 'head' in role:
        score += 20
        reasons.append("Decision maker role")
    elif 'manager' in role or 'lead' in role:
        score += 10
        reasons.append("Influencer role")

    # Industry scoring: match with offer's ideal use case (+20) or any industry (+10)
    industry = lead.get('industry', '').lower()
    ideal_use_cases = offer.get('ideal_use_cases', [])
    if any('saas' in industry and 'saas' in case.lower() for case in ideal_use_cases):
        score += 20
        reasons.append("Industry matches offer")
    elif industry:
        score += 10
        reasons.append("Has industry data")

    # Data completeness: all fields present (+10)
    if all(lead.get(field) for field in ['name', 'role', 'company', 'industry', 'location', 'linkedin_bio']):
        score += 10
        reasons.append("All fields present")

    return score, reasons

def get_ai_score(lead, offer):
    """Use OpenAI to score lead intent."""
    prompt = f"""
    Offer: {offer['name']}, Benefits: {offer['value_props']}, Ideal: {offer['ideal_use_cases']}
    Lead: {lead['name']}, {lead['role']}, {lead['company']}, {lead['industry']}, {lead['location']}, {lead['linkedin_bio']}
    Classify intent as High, Medium, or Low. Explain in 1-2 sentences.
    Format: Intent: [High/Medium/Low], Reasoning: [Explanation]
    """
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}]
    )
    text = response.choices[0].message.content
    intent = text.split(', Reasoning:')[0].replace('Intent: ', '').strip()
    reasoning = text.split(', Reasoning:')[1].strip() if ', Reasoning:' in text else "AI analysis completed."
    scores = {'High': 50, 'Medium': 30, 'Low': 10}
    return scores.get(intent, 10), reasoning

@app.route('/offer', methods=['POST'])
def create_offer():
    """Save a new offer."""
    data = request.get_json()
    offer_id = str(len(offers) + 1)
    offers[offer_id] = data
    return jsonify({'offer_id': offer_id}), 201

@app.route('/leads/upload', methods=['POST'])
def upload_leads():
    """Upload a CSV file with leads."""
    file = request.files['file']
    global leads
    leads = pd.read_csv(file).to_dict('records')
    return jsonify({'message': f'Uploaded {len(leads)} leads'}), 200

@app.route('/score', methods=['POST'])
def score_leads():
    """Score leads using rules and AI."""
    if not offers:
        return jsonify({'error': 'No offer available'}), 400
    offer = list(offers.values())[-1]  # Use the latest offer
    global results
    results = []

    for lead in leads:
        rule_score, rule_reasons = calculate_rule_score(lead, offer)
        ai_score, ai_reasoning = get_ai_score(lead, offer)
        total_score = rule_score + ai_score
        intent = 'High' if total_score >= 70 else 'Medium' if total_score >= 40 else 'Low'

        results.append({
            'name': lead['name'],
            'role': lead['role'],
            'company': lead['company'],
            'intent': intent,
            'score': total_score,
            'reasoning': f"Rules: {', '.join(rule_reasons)}. AI: {ai_reasoning}"
        })

    return jsonify({'message': f'Scored {len(results)} leads'}), 200

@app.route('/results', methods=['GET'])
def get_results():
    """Return scored leads."""
    return jsonify(results)

@app.route('/results/export', methods=['GET'])
def export_results():
    """Export results as CSV."""
    if not results:
        return jsonify({'error': 'No results available'}), 400
    df = pd.DataFrame(results)
    output = io.StringIO()
    df.to_csv(output, index=False)
    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode('utf-8')),
        mimetype='text/csv',
        as_attachment=True,
        attachment_filename=f'lead_scores_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    )

@app.route('/')
def home():
    print("Serving / route")  # Debug print
    return '''
    <!DOCTYPE html>
    <html>
    <head><title>Lead Scoring Service</title></head>
    <body><h1>Welcome to the Lead Scoring Service!</h1></body>
    </html>
    '''

@app.route('/favicon.ico')
def favicon():
    return '', 204

if __name__ == '__main__':
    app.run(debug=True)








