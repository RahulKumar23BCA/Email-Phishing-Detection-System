from flask import Flask, render_template, request, jsonify
import re
import random

app = Flask(__name__, static_folder='static', template_folder='templates')

# Heuristic keywords (weights) and threshold
KEYWORD_WEIGHTS = {
    'urgent': 15, 'verify': 15, 'suspended': 20, 'suspend': 20, 'locked': 20,
    'winner': 25, 'wire': 25, 'password': 15, 'otp': 15, 'refund': 15,
    'bitcoin': 25, 'lottery': 20, 'bank': 10, 'payment': 15, 'invoice': 10,
    'click': 5, 'link': 10, 'account': 10, 'confirm': 10, 'security': 8
}
THRESHOLD = 25

# Training dataset (small embedded CSV from user-provided code)
TRAIN_DATA = [
    {"email": "Subject: Account Suspension Notice - Verify identity immediately at http://secure-bank-verify.com", "label": "Phishing"},
    {"email": "Subject: Congratulations — You Won! $5,000 gift card. Claim prize now.", "label": "Phishing"},
    {"email": "Subject: Invoice Attached — Action Required. Please find attached invoice for last month.", "label": "Legitimate"},
    {"email": "Subject: Urgent: Payment Failure. Update billing details to avoid interruption.", "label": "Phishing"},
    {"email": "Subject: Team Lunch — Friday. Please fill out this poll with your choices.", "label": "Legitimate"},
    {"email": "Subject: Parcel Delivery Problem. Pay fee to reschedule at http://postpay-confirm.com", "label": "Phishing"},
    {"email": "Subject: Zoom Meeting — Project Review. Meeting tomorrow at 10:00 AM.", "label": "Legitimate"},
    {"email": "Subject: Security Alert — Password Reset. Verify account at http://secure-reset-account.com", "label": "Phishing"},
    {"email": "Subject: Welcome to Acme Newsletter. Enjoy curated weekly tips.", "label": "Legitimate"},
    {"email": "Subject: CEO Request. Urgent wire transfer of $12,000 required.", "label": "Phishing"}
]

SAMPLES = [d['email'] for d in TRAIN_DATA]


def calibrate_weights():
    """Simple calibration that boosts keyword weights according to frequency in phishing vs legitimate samples."""
    # Count occurrences
    phish_counts = {k:0 for k in KEYWORD_WEIGHTS}
    legit_counts = {k:0 for k in KEYWORD_WEIGHTS}
    for row in TRAIN_DATA:
        text = row['email'].lower()
        for k in KEYWORD_WEIGHTS:
            if k in text:
                if row['label'].lower().startswith('p'):
                    phish_counts[k] += 1
                else:
                    legit_counts[k] += 1
    # Simple ratio: new_weight = base_weight * (1 + (phish_count - legit_count)) but keep >=1
    for k, base in list(KEYWORD_WEIGHTS.items()):
        diff = phish_counts[k] - legit_counts[k]
        new_w = max(1, int(base * (1 + 0.25 * diff)))
        KEYWORD_WEIGHTS[k] = new_w
    print('Calibrated weights:', KEYWORD_WEIGHTS)

# Calibrate on startup
calibrate_weights()


def analyze_email(text: str) -> dict:
    """Heuristic scoring for phishing signals.
    Returns dict: {'score': int, 'triggers': [str], 'type': str}
    """
    result = {'score': 0, 'triggers': [], 'type': ''}
    if not text:
        return result

    text_lower = text.lower()

    # Keyword weighted scoring
    for kw, pts in KEYWORD_WEIGHTS.items():
        if re.search(r'\b' + re.escape(kw) + r'\b', text_lower):
            result['score'] += pts
            result['triggers'].append(kw)

    # Links are strong signal
    if ('http://' in text_lower) or ('https://' in text_lower) or ('www.' in text_lower) or ('click here' in text_lower) or ('href' in text_lower):
        result['score'] += 20
        result['triggers'].append('external link')

    # Repeated exclamation marks or excessive ALL-CAPS adds small weight
    if text.count('!') >= 2:
        result['score'] += 5
        result['triggers'].append('excessive punctuation')

    uppercase_count = sum(1 for c in text if c.isupper())
    if uppercase_count > 12:
        result['score'] += 5
        result['triggers'].append('excessive uppercase')

    # Determine a simple type if score passes threshold
    if result['score'] >= THRESHOLD:
        t = text_lower
        if ('http://' in t) or ('https://' in t) or ('www.' in t) or ('click' in t):
            result['type'] = 'Malicious Link'
        elif re.search(r'\b(otp|password|verify|confirm)\b', t):
            result['type'] = 'Credential Theft Attempt'
        elif re.search(r'\b(urgent|suspend|payment|invoice|wire)\b', t):
            result['type'] = 'Urgent Scam'
        else:
            result['type'] = 'Suspicious'

    return result


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json(force=True)
    email_text = data.get('email', '')
    res = analyze_email(email_text)
    is_phishing = res['score'] >= THRESHOLD
    label = 'PHISHING EMAIL' if is_phishing else 'LEGITIMATE EMAIL'

    return jsonify({
        'label': label,
        'score': res['score'],
        'threshold': THRESHOLD,
        'triggers': res['triggers'],
        'type': res['type']
    })


@app.route('/sample', methods=['GET'])
def sample():
    # Return a random sample email from SAMPLES
    return jsonify({'email': random.choice(SAMPLES)})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
