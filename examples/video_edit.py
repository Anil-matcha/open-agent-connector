import os

from happywan_api import HappyWanAPI

api = HappyWanAPI()
job = api.video_edit(
    video_url=os.environ.get("MUAPI_INPUT_VIDEO_URL", "https://example.com/source.mp4"),
    prompt="Change the background to a snowy mountain scene",
    resolution="1080p",
)
print(api.wait_for_completion(job["request_id"]))
