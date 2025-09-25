***Simple Lead Scoring Service***

**Overview**
This is a simple Flask backend that scores leads for a product offer using rules and AI (OpenAI). It takes offer details and a CSV of leads, then assigns each lead a score (0–100) and intent (High/Medium/Low). Updated for modern Python packages (2025).

**Setup**
1.Clone the repo:

git clone <your-repo-url>
cd lead-scoring-service

2.Create a virtual environment and install dependencies:

python -m venv venv
venv\Scripts\activate  # On Windows
pip install -r requirements.txt

3.Update app.py with your OpenAI API key:

client = OpenAI(api_key='your-openai-api-key')

4.Run the app:

python app.py


**API Usage**
1.Create Offer:

curl -X POST http://localhost:5000/offer -H "Content-Type: application/json" -d '{"name": "AI Outreach Automation", "value_props": ["24/7 outreach", "6x more meetings"], "ideal_use_cases": ["B2B SaaS mid-market"]}'

2.Upload Leads (use a leads.csv file):

curl -X POST http://localhost:5000/leads/upload -F "file=@leads.csv"

3.Score Leads:

curl -X POST http://localhost:5000/score

4.Get Results:

curl http://localhost:5000/results

5.Export Results as CSV:

curl http://localhost:5000/results/export -o results.csv

**Scoring Logic**
*Rules (up to 50 points):*
1.Role: CEO/CTO/Head (+20), Manager/Lead (+10).
2.Industry: Matches offer's use case (+20), any industry (+10).
3.Data: All fields present (+10).

*AI (up to 50 points):*
1.Sends lead and offer details to OpenAI.
2.High intent = 50, Medium = 30, Low = 10.
3.Total Score: Rules + AI. Intent: High (≥70), Medium (≥40), Low (<40).

**AI Prompt**
The AI gets a prompt with offer details (name, benefits, ideal use cases) and lead details (name, role, etc.). It returns intent (High/Medium/Low) and a short explanation.

**Deployment**

Deployed on Render: <your-render-url> (update after deploying).

**Testing**

Run unit tests for rule scoring:
python -m unittest test_rules.py

**Notes**

1.Uses modern package versions (Flask 3+, pandas 2+, openai 1+) for easy installation on Windows.
2.The app uses in-memory storage for simplicity.
3.The CSV export feature is included.
4.Tests cover basic rule scoring cases.