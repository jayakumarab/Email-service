import json

def add_new_endpoints():
    with open('SyncRivo_Postman_Collection.json', 'r', encoding='utf-8') as f:
        d = json.load(f)
        
    e1 = {
        'name': '20. Event Invite',
        'request': {
            'method': 'POST',
            'header': [{'key': 'Content-Type', 'value': 'application/json'}],
            'body': {
                'mode': 'raw',
                'raw': '{\n  "to": "abjayak32@gmail.com",\n  "user_name": "Test User",\n  "event_name": "SyncRivo Masterclass",\n  "description": "Learn how to master SyncRivo.",\n  "location": "Zoom / Online",\n  "start_time_iso": "2026-10-15T14:00:00Z",\n  "end_time_iso": "2026-10-15T15:00:00Z",\n  "join_url": "https://zoom.us/j/123"\n}'
            },
            'url': {
                'raw': 'http://127.0.0.1:8000/events/invite',
                'protocol': 'http',
                'host': ['127', '0', '0', '1'],
                'port': '8000',
                'path': ['events', 'invite']
            }
        }
    }
    
    e2 = {
        'name': '21. Event Countdown',
        'request': {
            'method': 'POST',
            'header': [{'key': 'Content-Type', 'value': 'application/json'}],
            'body': {
                'mode': 'raw',
                'raw': '{\n  "to": "abjayak32@gmail.com",\n  "user_name": "Test User",\n  "event_name": "SyncRivo Masterclass",\n  "time_left": "24 Hours",\n  "join_url": "https://zoom.us/j/123"\n}'
            },
            'url': {
                'raw': 'http://127.0.0.1:8000/events/countdown',
                'protocol': 'http',
                'host': ['127', '0', '0', '1'],
                'port': '8000',
                'path': ['events', 'countdown']
            }
        }
    }
    
    e3 = {
        'name': '22. Feedback NPS',
        'request': {
            'method': 'POST',
            'header': [{'key': 'Content-Type', 'value': 'application/json'}],
            'body': {
                'mode': 'raw',
                'raw': '{\n  "to": "abjayak32@gmail.com",\n  "user_name": "Test User",\n  "user_id": "USR_898",\n  "webhook_url": "http://127.0.0.1:8000/feedback/submit"\n}'
            },
            'url': {
                'raw': 'http://127.0.0.1:8000/feedback/nps',
                'protocol': 'http',
                'host': ['127', '0', '0', '1'],
                'port': '8000',
                'path': ['feedback', 'nps']
            }
        }
    }
    
    e4 = {
        'name': '23. Feedback Review',
        'request': {
            'method': 'POST',
            'header': [{'key': 'Content-Type', 'value': 'application/json'}],
            'body': {
                'mode': 'raw',
                'raw': '{\n  "to": "abjayak32@gmail.com",\n  "user_name": "Test User",\n  "user_id": "USR_898",\n  "webhook_url": "http://127.0.0.1:8000/feedback/submit"\n}'
            },
            'url': {
                'raw': 'http://127.0.0.1:8000/feedback/review',
                'protocol': 'http',
                'host': ['127', '0', '0', '1'],
                'port': '8000',
                'path': ['feedback', 'review']
            }
        }
    }
    
    d['item'].extend([e1, e2, e3, e4])
    
    with open('SyncRivo_Postman_Collection.json', 'w', encoding='utf-8') as f:
        json.dump(d, f, indent=2)

if __name__ == "__main__":
    add_new_endpoints()
