import os

from happywan_api import HappyWanAPI

api = HappyWanAPI()
job = api.reference_to_video(
    prompt="The character walks through a neon market at night",
    images_list=[os.environ.get("MUAPI_REFERENCE_IMAGE_URL", "https://example.com/character.jpg")],
    duration=5,
    resolution="720p",
)
print(api.wait_for_completion(job["request_id"]))
