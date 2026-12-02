"""Small Python client for Wan 3 and HappyHorse 1.1 video generation via MuAPI.

HappyWan itself is not available on MuAPI yet. This client targets the two live
model families it is reported to combine, so your integration code is ready if
and when a HappyWan route is confirmed.
"""

import os
import time

import requests


class HappyWanAPI:
    """Submit Wan 3 / HappyHorse 1.1 video jobs and poll their results."""

    def __init__(self, api_key=None, base_url="https://api.muapi.ai/api/v1"):
        self.api_key = api_key or os.environ.get("MUAPI_API_KEY")
        if not self.api_key:
            raise ValueError("Set MUAPI_API_KEY or pass api_key to HappyWanAPI")
        self.base_url = base_url.rstrip("/")
        self.headers = {"x-api-key": self.api_key, "Content-Type": "application/json"}

    def _submit(self, route, payload):
        response = requests.post(
            f"{self.base_url}/{route}", headers=self.headers, json=payload, timeout=60
        )
        response.raise_for_status()
        return response.json()

    def wan_text_to_video(self, prompt, resolution="720p", duration=5):
        """Submit a Wan 3.0 text-to-video job."""
        return self._submit(
            "wan3.0-text-to-video",
            {"prompt": prompt, "resolution": resolution, "duration": duration},
        )

    def wan_image_to_video(
        self, image_url, prompt="", last_image=None, resolution="720p", duration=5
    ):
        """Submit a Wan 3.0 image-to-video job (start image, optional end image)."""
        payload = {
            "prompt": prompt,
            "image_url": image_url,
            "resolution": resolution,
            "duration": duration,
        }
        if last_image:
            payload["last_image"] = last_image
        return self._submit("wan3.0-image-to-video", payload)

    def wan_reference_to_video(
        self,
        prompt,
        images_list=None,
        videos_list=None,
        audios_list=None,
        resolution="720p",
        duration=5,
    ):
        """Submit a Wan 3.0 reference-to-video job (up to 10 images, 5 videos, 5 audio)."""
        payload = {"prompt": prompt, "resolution": resolution, "duration": duration}
        if images_list:
            payload["images_list"] = images_list
        if videos_list:
            payload["videos_list"] = videos_list
        if audios_list:
            payload["audios_list"] = audios_list
        return self._submit("wan3.0-reference-to-video", payload)

    def happy_horse_text_to_video(
        self, prompt, aspect_ratio="16:9", duration=5, resolution="720p"
    ):
        """Submit a HappyHorse 1.1 text-to-video job."""
        return self._submit(
            "happy-horse-1.1-text-to-video",
            {
                "prompt": prompt,
                "aspect_ratio": aspect_ratio,
                "duration": duration,
                "resolution": resolution,
            },
        )

    def reference_to_video(
        self, prompt, images_list, aspect_ratio="16:9", duration=5, resolution="720p"
    ):
        """Submit a HappyHorse 1.1 reference-to-video job (1-9 public image URLs)."""
        if not images_list or len(images_list) > 9:
            raise ValueError("images_list must contain between 1 and 9 image URLs")
        return self._submit(
            "happy-horse-1.1-reference-to-video",
            {
                "prompt": prompt,
                "images_list": images_list,
                "aspect_ratio": aspect_ratio,
                "duration": duration,
                "resolution": resolution,
            },
        )

    def image_to_video(
        self, images_list, prompt="", aspect_ratio="16:9", duration=5, resolution="720p"
    ):
        """Submit a HappyHorse 1.1 image-to-video job."""
        if not images_list:
            raise ValueError("images_list must contain at least one image URL")
        return self._submit(
            "happy-horse-1.1-image-to-video",
            {
                "images_list": images_list,
                "prompt": prompt,
                "aspect_ratio": aspect_ratio,
                "duration": duration,
                "resolution": resolution,
            },
        )

    def video_edit(self, video_url, prompt, audio_setting="origin", resolution="1080p"):
        """Submit a HappyHorse 1.1 natural-language video-edit job."""
        return self._submit(
            "happy-horse-1.1-video-edit",
            {
                "video_url": video_url,
                "prompt": prompt,
                "audio_setting": audio_setting,
                "resolution": resolution,
            },
        )

    def get_result(self, request_id):
        response = requests.get(
            f"{self.base_url}/predictions/{request_id}/result",
            headers={"x-api-key": self.api_key},
            timeout=60,
        )
        response.raise_for_status()
        return response.json()

    def wait_for_completion(self, request_id, timeout=900, poll_interval=3):
        """Poll until completion or failure; return the final response JSON."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            result = self.get_result(request_id)
            status = result.get("status")
            if status == "completed":
                return result
            if status == "failed":
                raise RuntimeError(result)
            time.sleep(poll_interval)
        raise TimeoutError(f"Generation {request_id} did not finish within {timeout}s")
