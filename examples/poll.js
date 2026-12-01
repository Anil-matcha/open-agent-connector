// Node 18+ : MUAPI_API_KEY=... node examples/poll.js
const BASE = "https://api.muapi.ai/api/v1";
const headers = { "x-api-key": process.env.MUAPI_API_KEY, "Content-Type": "application/json" };

async function main() {
  const submit = await fetch(`${BASE}/wan3.0-text-to-video`, {
    method: "POST",
    headers,
    body: JSON.stringify({
      prompt: "A cinematic aerial shot of mist moving through a mountain valley at sunrise.",
      resolution: "720p",
      duration: 5,
    }),
  });
  if (!submit.ok) throw new Error(`Submit failed: ${submit.status}`);
  const { request_id } = await submit.json();

  for (;;) {
    const res = await fetch(`${BASE}/predictions/${request_id}/result`, { headers });
    const result = await res.json();
    if (result.status === "completed") return console.log(result);
    if (result.status === "failed") throw new Error(JSON.stringify(result));
    await new Promise((r) => setTimeout(r, 3000));
  }
}

main();
