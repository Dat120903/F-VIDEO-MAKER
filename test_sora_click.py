import asyncio
import time
from sora_tool.core.client_factory import create_sora_client

from sora_tool.core.models import Job
import uuid

async def test_generate():
    print("Testing Sora Generation Button Click...")
    client = create_sora_client(platform="sora")
    
    # Create a real job object
    job = Job(
        prompt_text="test click " + str(time.time()),
        account_id="test@test.com"
    )
    
    try:
        print("Calling _create_video_async...")
        await client._create_video_async(prompt="test click " + str(time.time()), job_id=str(uuid.uuid4()))
        print("Click Successful! Check browser.")
        await asyncio.sleep(15) 
    except Exception as e:
        print(f"Error test: {e}")
    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(test_generate())
