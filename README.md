# HappyWan API — Python Client and Wan 3 / HappyHorse Video Examples

[![Powered by MuAPI](https://img.shields.io/badge/Powered%20by-MuAPI-6366f1?style=flat-square)](https://muapi.ai)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/)

> **Status: HappyWan is not available on MuAPI.** HappyWan is a reported video model described as a blend of Wan and HappyHorse, with claimed support for 50 reference inputs and 45-second clips. Those figures come from an unverified social post, and no official release, endpoint, or pricing has been announced. This repository does **not** call a HappyWan endpoint.

What it does provide: a small, working Python client and examples for the two live model families HappyWan is said to combine, **Wan 3.0** and **HappyHorse 1.1**, on MuAPI. MuAPI uses an asynchronous submit-and-poll workflow, so each job returns a request ID before the video is ready.

## Related Projects

- [HappyWan API watch page on MuAPI](https://muapi.ai/happywan), updated if availability is confirmed.
- [Wan 3 API](https://muapi.ai/wan-3): live Wan 3.0 text, image and reference video models.
- [HappyHorse 1.1 API](https://muapi.ai/happyhorse-1.1): live text, image, reference and edit endpoints.
- [MuAPI API reference](https://muapi.ai/docs/api-reference)
- [MuAPI API keys](https://muapi.ai/access-keys)

## Installation

```bash
git clone https://github.com/Anil-matcha/HappyWan-API.git
cd HappyWan-API
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export MUAPI_API_KEY="your_muapi_api_key"
```

## Wan 3.0 text-to-video

```bash
python -m examples.text_to_video
```

```python
from happywan_api import HappyWanAPI

api = HappyWanAPI()  # Reads MUAPI_API_KEY from the environment
job = api.wan_text_to_video("A misty mountain valley at sunrise", resolution="720p", duration=5)
print(api.wait_for_completion(job["request_id"]))
```

## HappyHorse 1.1 reference-to-video

Takes a prompt plus 1–9 public reference image URLs.

```bash
export MUAPI_REFERENCE_IMAGE_URL="https://example.com/character.jpg"
python -m examples.reference_to_video
```

## cURL

```bash
curl -X POST https://api.muapi.ai/api/v1/wan3.0-text-to-video \
  -H "x-api-key: $MUAPI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"prompt":"A misty mountain valley at sunrise","resolution":"720p","duration":5}'

# Response: {"request_id":"REQUEST_ID"}
curl https://api.muapi.ai/api/v1/predictions/REQUEST_ID/result \
  -H "x-api-key: $MUAPI_API_KEY"
```

## FAQ

**Is the HappyWan API available?** No. Not on MuAPI and not confirmed anywhere officially.

**Does HappyWan support 50 references and 45 seconds?** That is the claim in an unverified post. Treat it as unconfirmed.

**What should I use today?** Wan 3.0 or HappyHorse 1.1 through the examples above.

## License

MIT
