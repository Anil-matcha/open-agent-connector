from happywan_api import HappyWanAPI

api = HappyWanAPI()
job = api.wan_text_to_video(
    "A cinematic aerial shot of mist moving through a mountain valley at sunrise.",
    resolution="720p",
    duration=5,
)
print(api.wait_for_completion(job["request_id"]))
