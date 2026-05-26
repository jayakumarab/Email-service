import json

def add_bulk_endpoints():
    with open('SyncRivo_Postman_Collection.json', 'r', encoding='utf-8') as f:
        d = json.load(f)
        
    bulk1 = {
        'name': '15. Bulk Send',
        'request': {
            'method': 'POST',
            'header': [{'key': 'Content-Type', 'value': 'application/json'}],
            'body': {
                'mode': 'raw',
                'raw': '{\n  "recipients": ["abjayak32@gmail.com", "test@syncrivo.ai"],\n  "subject": "Huge Product Launch!",\n  "body_html": "<h1>We are launching today!</h1>",\n  "campaign_name": "Launch2026"\n}'
            },
            'url': {
                'raw': 'http://127.0.0.1:8000/bulk/send',
                'protocol': 'http',
                'host': ['127', '0', '0', '1'],
                'port': '8000',
                'path': ['bulk', 'send']
            }
        }
    }
    
    bulk2 = {
        'name': '16. Bulk Job Status',
        'request': {
            'method': 'GET',
            'header': [],
            'url': {
                'raw': 'http://127.0.0.1:8000/bulk/status/YOUR_JOB_ID',
                'protocol': 'http',
                'host': ['127', '0', '0', '1'],
                'port': '8000',
                'path': ['bulk', 'status', 'YOUR_JOB_ID']
            }
        }
    }
    
    d['item'].extend([bulk1, bulk2])
    
    with open('SyncRivo_Postman_Collection.json', 'w', encoding='utf-8') as f:
        json.dump(d, f, indent=2)

if __name__ == "__main__":
    add_bulk_endpoints()
