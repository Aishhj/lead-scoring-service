import unittest
from app import calculate_rule_score

class TestRuleScoring(unittest.TestCase):
    def setUp(self):
        self.offer = {
            'name': 'AI Outreach Automation',
            'value_props': ['24/7 outreach', '6x more meetings'],
            'ideal_use_cases': ['B2B SaaS mid-market']
        }

    def test_decision_maker(self):
        lead = {
            'name': 'Ava Patel',
            'role': 'CEO',
            'company': 'FlowMetrics',
            'industry': 'B2B SaaS mid-market',
            'location': 'NY',
            'linkedin_bio': 'Experienced executive'
        }
        score, _ = calculate_rule_score(lead, self.offer)
        self.assertEqual(score, 50)  # 20 (role) + 20 (industry) + 10 (complete)

    def test_incomplete_data(self):
        lead = {
            'name': 'John Doe',
            'role': 'Manager',
            'company': 'TechCorp',
            'industry': 'Software'
        }
        score, _ = calculate_rule_score(lead, self.offer)
        self.assertEqual(score, 20)  # 10 (role) + 10 (industry)

if __name__ == '__main__':
    unittest.main()