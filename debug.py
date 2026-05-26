import asyncio
from modules.tracking.router import analytics_summary

async def main():
    try:
        res = await analytics_summary()
        print(res)
    except Exception as e:
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
