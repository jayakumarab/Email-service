import json
import httpx
import asyncio

async def test_postman_collection():
    try:
        with open('SyncRivo_Postman_Collection.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"Error loading Postman collection: {e}")
        return

    items = []
    
    # Postman collections can be nested. A simple recursive function to extract requests.
    def extract_requests(item_list):
        for item in item_list:
            if 'item' in item:
                extract_requests(item['item'])
            elif 'request' in item:
                req = item['request']
                method = req.get('method', 'GET')
                url_obj = req.get('url', {})
                if isinstance(url_obj, dict):
                    url = url_obj.get('raw', '')
                else:
                    url = url_obj
                
                # Extract payload
                payload = None
                body = req.get('body', {})
                mode = body.get('mode')
                if mode == 'raw':
                    try:
                        payload = json.loads(body.get('raw', '{}'))
                    except:
                        payload = body.get('raw')
                elif mode == 'formdata':
                    payload = {param.get('key'): param.get('value') for param in body.get('formdata', [])}
                elif mode == 'urlencoded':
                    payload = {param.get('key'): param.get('value') for param in body.get('urlencoded', [])}

                items.append({
                    'name': item.get('name', 'Unknown'),
                    'method': method,
                    'url': url,
                    'payload': payload,
                    'mode': mode
                })

    extract_requests(data.get('item', []))
    
    print(f"Found {len(items)} endpoints in Postman collection.")
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        for idx, test in enumerate(items):
            print(f"\n[{idx+1}/{len(items)}] Testing {test['name']} ({test['method']} {test['url']})")
            
            # Replace postman variables like {{base_url}} if necessary
            url = test['url'].replace('{{base_url}}', 'http://127.0.0.1:8000')
            if url.startswith('/'):
                url = 'http://127.0.0.1:8000' + url
            
            try:
                if test['method'] == 'GET':
                    response = await client.get(url)
                elif test['method'] == 'POST':
                    if test['mode'] in ['formdata', 'urlencoded']:
                        response = await client.post(url, data=test['payload'])
                    else:
                        # Assuming JSON payload if raw or dict
                        if isinstance(test['payload'], dict):
                            response = await client.post(url, json=test['payload'])
                        else:
                            response = await client.post(url, content=test['payload'])
                else:
                    print(f"   [SKIP] Unsupported method {test['method']}")
                    continue
                
                if response.status_code in (200, 201):
                    print(f"   [OK] SUCCESS ({response.status_code})")
                else:
                    print(f"   [FAIL] FAILED ({response.status_code})")
                    print(f"   Error: {response.text[:200]}")
            except Exception as e:
                print(f"   [-] ERROR: {type(e).__name__} - {e}")
            
            await asyncio.sleep(0.5)

if __name__ == '__main__':
    asyncio.run(test_postman_collection())
