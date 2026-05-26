import json
import re

def renumber_postman():
    with open('SyncRivo_Postman_Collection.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    items = data.get('item', [])
    for idx, item in enumerate(items):
        name = item.get('name', '')
        # Remove any existing prefix like "1. ", "7b. ", etc.
        clean_name = re.sub(r'^\d+[a-z]?\.\s*', '', name)
        item['name'] = f"{idx+1}. {clean_name}"
    
    with open('SyncRivo_Postman_Collection.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4)
        
    print("Renumbered 24 APIs.")

if __name__ == '__main__':
    renumber_postman()
