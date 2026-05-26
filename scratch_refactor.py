import os
import re

ROUTERS = [
    'modules/marketing/router.py',
    'modules/support/router.py',
    'modules/auth/router.py',
    'modules/events/router.py',
    'modules/feedback/router.py',
    'modules/contacts/router.py',
]

def refactor_router(filepath):
    if not os.path.exists(filepath):
        print(f"Skipping {filepath}, does not exist.")
        return

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Add BackgroundTasks and status to imports
    if 'BackgroundTasks' not in content:
        content = re.sub(r'from fastapi import (.+)', r'from fastapi import \1, BackgroundTasks, status', content, count=1)

    # 2. Add background_tasks: BackgroundTasks to async def
    # Example: async def marketing_newsletter(req: MarketingNewsletterRequest):
    content = re.sub(r'(async def [a-zA-Z0-9_]+\(.*Request)(?=\):)', r'\1, background_tasks: BackgroundTasks', content)

    # 3. Add status_code=status.HTTP_202_ACCEPTED to @router.post
    content = re.sub(r'(@router\.post\("[^"]+", )summary=', r'\1status_code=status.HTTP_202_ACCEPTED, summary=', content)

    # 4. Replace result = await send_xxx( with background_tasks.add_task(send_xxx,
    content = re.sub(r'result\s*=\s*await\s+(send_[a-zA-Z0-9_]+)\(', r'background_tasks.add_task(\1,', content)

    # 5. Replace return {"success": True, **result} with return {"success": True, "message": "Email queued for delivery"}
    content = re.sub(r'return\s*\{"success":\s*True,\s*\*\*result\}', r'return {"success": True, "message": "Email queued for delivery"}', content)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Refactored {filepath}")

for r in ROUTERS:
    refactor_router(r)

