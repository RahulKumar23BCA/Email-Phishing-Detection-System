import json
import urllib.request

samples = {
    'legit': 'Subject: Team Lunch — Friday. Please fill out this poll with your choices.',
    'phish': 'URGENT: Your account will be suspended! Click here http://phish.example.com to verify your password. OTP: 123456'
}

def post_analyze(text):
    req = urllib.request.Request('http://127.0.0.1:5000/analyze', data=json.dumps({'email': text}).encode(), headers={'Content-Type':'application/json'})
    return urllib.request.urlopen(req, timeout=10).read().decode()

def get_sample():
    return urllib.request.urlopen('http://127.0.0.1:5000/sample', timeout=10).read().decode()

if __name__ == '__main__':
    print('LEGIT RESPONSE:')
    try:
        print(post_analyze(samples['legit']))
    except Exception as e:
        print('Error:', e)

    print('\nPHISH RESPONSE:')
    try:
        print(post_analyze(samples['phish']))
    except Exception as e:
        print('Error:', e)

    print('\nSAMPLE ENDPOINT:')
    try:
        print(get_sample())
    except Exception as e:
        print('Error:', e)
