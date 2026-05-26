import json

def add_auth_endpoints():
    with open('SyncRivo_Postman_Collection.json', 'r', encoding='utf-8') as f:
        d = json.load(f)
        
    auth1 = {
        'name': '17. Auth Signup',
        'request': {
            'method': 'POST',
            'header': [{'key': 'Content-Type', 'value': 'application/json'}],
            'body': {
                'mode': 'raw',
                'raw': '{\n  "to": "abjayak32@gmail.com",\n  "user_name": "New User",\n  "verification_url": "https://syncrivo.ai/verify?token=123"\n}'
            },
            'url': {
                'raw': 'http://127.0.0.1:8000/auth/signup',
                'protocol': 'http',
                'host': ['127', '0', '0', '1'],
                'port': '8000',
                'path': ['auth', 'signup']
            }
        }
    }
    
    auth2 = {
        'name': '18. Auth Login (OTP/Magic Link)',
        'request': {
            'method': 'POST',
            'header': [{'key': 'Content-Type', 'value': 'application/json'}],
            'body': {
                'mode': 'raw',
                'raw': '{\n  "to": "abjayak32@gmail.com",\n  "user_name": "Existing User",\n  "otp_code": "845921",\n  "magic_link": "https://syncrivo.ai/magic-login?token=abc"\n}'
            },
            'url': {
                'raw': 'http://127.0.0.1:8000/auth/login',
                'protocol': 'http',
                'host': ['127', '0', '0', '1'],
                'port': '8000',
                'path': ['auth', 'login']
            }
        }
    }
    
    auth3 = {
        'name': '19. Auth Security Alert',
        'request': {
            'method': 'POST',
            'header': [{'key': 'Content-Type', 'value': 'application/json'}],
            'body': {
                'mode': 'raw',
                'raw': '{\n  "to": "abjayak32@gmail.com",\n  "user_name": "Existing User",\n  "device_name": "MacBook Pro",\n  "browser": "Chrome 114",\n  "ip_address": "192.168.1.100",\n  "location": "San Francisco, CA",\n  "secure_account_url": "https://syncrivo.ai/secure"\n}'
            },
            'url': {
                'raw': 'http://127.0.0.1:8000/auth/security-alert',
                'protocol': 'http',
                'host': ['127', '0', '0', '1'],
                'port': '8000',
                'path': ['auth', 'security-alert']
            }
        }
    }
    
    d['item'].extend([auth1, auth2, auth3])
    
    with open('SyncRivo_Postman_Collection.json', 'w', encoding='utf-8') as f:
        json.dump(d, f, indent=2)

if __name__ == "__main__":
    add_auth_endpoints()
