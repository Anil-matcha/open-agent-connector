import os

from happywan_api import HappyWanAPI

api = HappyWanAPI()
job = api.image_to_video(
    images_list=[os.environ.get("MUAPI_INPUT_IMAGE_URL", "https://example.com/source.jpg")],
    prompt="A gentle breeze moves through the scene",
    resolution="720p",
)
print(api.wait_for_completion(job["request_id"]))
