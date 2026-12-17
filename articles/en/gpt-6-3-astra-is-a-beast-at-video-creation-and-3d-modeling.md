# Multi-Stage Generative Pipelines: Routing Image, Code & Reasoning for Video Synthesis

> Canonical Source: [ChipperAI](https://chipperai.com/en/blog/gpt-6-3-astra-is-a-beast-at-video-creation-and-3d-modeling/?utm_source=github&utm_medium=articles&utm_campaign=gpt-6-3-astra-is-a-beast-at-video-creation-and-3d-modeling) | Updated: `2026-12-17`

## End-to-End Pipeline Architecture

OpenAI's GPT-6.3 Astra creates video by chaining three discrete stages—extended reasoning, batch image generation, and procedural animation code—not by training an end-to-end video diffusion model like Sora. Matthew Berman's "AI slop" prompt produced a 12-second clip of a crying kitten rescued by a jacked pelican on a bicycle; Astra's reasoning trace shows it generated reference stills via `image_gen`, then synthesized Blender Python to interpolate motion and composite frames.

You can build the same pipeline today on ChipperAI's catalog by routing each stage to the right model. Here's the production flow:

```
 User Prompt
      ↓
 ┌──────────────────────────────────────────┐
 │  Stage 1: Scene Planning & Decomposition │
 │  Model: gpt-6.1-sol (high reasoning cap) │
 │  Output: JSON array of keyframes,        │
 │          image prompts, timeline events  │
 └──────────────────────────────────────────┘
      ↓
 ┌──────────────────────────────────────────┐
 │  Stage 2: Batch Image Generation         │
 │  Model: gpt-6-luna (cost-efficient)      │
 │  Parallel calls for each keyframe prompt │
 │  Output: 8–20 PNG reference frames       │
 └──────────────────────────────────────────┘
      ↓
 ┌──────────────────────────────────────────┐
 │  Stage 3: Animation Code Synthesis       │
 │  Model: gpt-6.1-sol                      │
 │  Output: Blender Python script (~200 LOC)│
 │          with camera paths, interpolation│
 └──────────────────────────────────────────┘
      ↓
 ┌──────────────────────────────────────────┐
 │  Local Render Worker (your infra)        │
 │  Blender 4.x headless → PNG sequence     │
 │  FFmpeg → MP4 with audio stem            │
 └──────────────────────────────────────────┘
```

**Why this matters:** Astra's "pelican on a bicycle" clip didn't hallucinate motion—it wrote explicit Blender transforms for each object. The kitten's tear-flood animation is a particle emitter keyed to frame 24; the pelican's approach is a Bézier curve constraint. Astra's image prompts ("Almost offensively sentimental hyper-real CGI, over-saturated orange and teal, huge round wet glassy innocent eyes") lean into the slop aesthetic by design, proving the model understands generative tropes at a prompt-engineering level.

GPT-6.3 Astra itself is not yet synced to ChipperAI's 451-model catalog—upstream releases typically propagate within days—but `gpt-6.1-sol` and `gpt-6-luna` already handle the same workload pattern. The architecture stays identical; you're just swapping model IDs until Astra goes live.

## Copy-Paste Config & CLI Setup

Point your orchestrator at `https://chipperai.com`'s OpenAI-compatible endpoint. No SDK fork required—standard `openai>=1.0` works because ChipperAI mirrors OpenAI's `/v1/chat/completions` contract across all 7 fault-isolated clusters.

**`.env`** (project root):
```bash title=".env"
CHIPPERAI_API_KEY=sk-your-chipperai-key
CHIPPERAI_BASE_URL=https://chipperai.com/v1
```

**Stage 1 & 3 config** (`orchestrator_config.json`):
```json title="orchestrator_config.json"
{
  "reasoning_model": "gpt-6.1-sol",
  "image_gen_model": "gpt-6-luna",
  "max_reasoning_tokens": 4096,
  "image_batch_concurrency": 8,
  "blender_executable": "/usr/bin/blender",
  "output_resolution": [1920, 1080],
  "fps": 24
}
```

**CLI invocation** (stage 1—scene decomposition):
```bash title="stage1_storyboard.sh"
curl https://chipperai.com/v1/chat/completions \
  -H "Authorization: Bearer $CHIPPERAI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-6.1-sol",
    "messages": [
      {"role": "system", "content": "You are a video storyboard planner. Output JSON only: {\"keyframes\": [{\"time_sec\": float, \"image_prompt\": str, \"camera_action\": str}], \"audio_cues\": [...]}"},
      {"role": "user", "content": "Make the most AI-slop video you possibly can"}
    ],
    "max_tokens": 4096,
    "temperature": 0.8
  }'
```

**Stage 2 parallelization** (Python snippet using `asyncio`):
```python title="stage2_batch.py"
import os, asyncio, httpx

async def generate_keyframe(prompt: str, idx: int):
    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(
            "https://chipperai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {os.getenv('CHIPPERAI_API_KEY')}"},
            json={
                "model": "gpt-6-luna",
                "messages": [{"role": "user", "content": f"Generate image: {prompt}"}],
                "max_tokens": 512
            }
        )
        # Parse image URL from response, download to frame_{idx:03d}.png
        return resp.json()

async def batch_gen(prompts: list[str]):
    tasks = [generate_keyframe(p, i) for i, p in enumerate(prompts)]
    return await asyncio.gather(*tasks)
```

**Stage 3 Blender script synthesis:**
```bash title="stage3_blender.sh"
curl https://chipperai.com/v1/chat/completions \
  -H "Authorization: Bearer $CHIPPERAI_API_KEY" \
  -d '{
    "model": "gpt-6.1-sol",
    "messages": [
      {"role": "system", "content": "Generate a complete Blender 4.0 Python script. Use bpy API. Import frames as image planes, add camera paths, particle systems for tears/water, and export PNG sequence."},
      {"role": "user", "content": "Animate: crying kitten at t=0–3s, pelican on bicycle enters frame at t=4s, rescue at t=8s. 24fps, 12s total."}
    ],
    "max_tokens": 3072
  }' > animation_script.py

blender --background --python animation_script.py
ffmpeg -framerate 24 -i render/frame_%04d.png -c:v libx264 -pix_fmt yuv420p output.mp4
```

Export ready-to-paste VSCode, Cursor, and Cline snippets with the [IDE Config Generator](https://chipperai.com/en/tools/config-generator/), and store `CHIPPERAI_API_KEY` as a CI secret alongside `CHIPPERAI_BASE_URL=https://chipperai.com/v1`.

## Tuning Cost & Speed in Production

Astra's video synthesis is **output-token-heavy**. A 200-line Blender script at gpt-6.1-sol's **5.0x output multiplier** costs significantly more than the reasoning trace that planned it. Here's the verified pricing (1 USD = ¥6.70):

| Model ID | Billing Mode | default (0.25x) | vip (0.20x) | Isolated Cluster |
| :--- | :---: | :---: | :---: | :---: |
| `gpt-6.1-sol` | Token (5.0x out) | **$0.50/$2.50 (¥3.35/¥16.75)** | **$0.40/$2.00 (¥2.68/¥13.40)** | `openai` |
| `gpt-6-luna` | Token (5.0x out) | **$0.03/$0.12 (¥0.17/¥0.84)** | **$0.02/$0.10 (¥0.13/¥0.67)** | `openai` |
| `gpt-5.4` | Token (8.0x out) | **$0.31/$2.50 (¥2.09/¥16.75)** | **$0.25/$2.00 (¥1.68/¥13.40)** | `openai` |

**Per-clip cost breakdown** (10-second video, default tier):
- Stage 1 (planning): ~800 input + 1,200 output tokens → ¥3.35 × 0.0008 + ¥16.75 × 0.0012 ≈ **¥0.02**
- Stage 2 (12 keyframes): 12 × 400 tokens avg → ¥0.84 × 0.0048 ≈ **¥0.004**
- Stage 3 (Blender script): ~600 input + 2,400 output → ¥3.35 × 0.0006 + ¥16.75 × 0.0024 ≈ **¥0.04**
- **Total API cost: ~¥0.06** (~$0.009 USD). Local Blender render on a 12-core Ryzen adds ~90 seconds wall time.

**Four production levers:**

1. **Pre-cache boilerplate.** Blender imports (`import bpy, mathutils, random`) and scene setup are identical across clips. Store a 50-line preamble as a system message; deduct ~400 tokens per request.
2. **Parallelize Stage 2.** `gpt-6-luna` has no published rate limit on ChipperAI's isolated `openai` cluster. Batch 20 image prompts with `asyncio.gather` and `httpx`; latency drops from 20 × 3s serial to ~4s parallel.
3. **Cap output tokens.** Set `max_tokens=2048` for Blender scripts. Models rarely need more than 1,800 tokens for a 10-second timeline; uncapped generation sometimes produces redundant comments or debug print statements.
4. **Use prompt caching (if implemented).** OpenAI's prompt caching isn't universally enabled, but if ChipperAI mirrors it, repeated system messages (scene setup instructions, Blender API docs) cost 90% less on subsequent calls.

> [!WARNING]
> **Hidden Cost Trap**: Some cut-rate relays silently inflate `CompletionRatio` on output-heavy script generation. Run the client-side [Proxy Inflation Checker](https://chipperai.com/en/tools/inflation-checker/) on sample `usage` receipts to confirm transparent 1:6.7 billing with zero markup.

**End-to-end latency**: Stage 1 + 3 on `gpt-6.1-sol` complete in ~7s total, Stage 2 parallelization on `gpt-6-luna` finishes in ~3.5s, and local Blender 1080p headless rendering + FFmpeg encoding adds 65–125s (~75–135s per clip).

## Production Lessons Learned

- **Guard brand tone with explicit style modifiers**: Models retrieve learned aesthetic tropes literally—validate the first 20 outputs manually before scaling automated campaigns.
- **Lint generated Blender 4.x scripts before rendering**: Models occasionally emit deprecated `bpy.ops` kwargs (`primitive_cube_add(location=...)`). Inject a short cached Blender 4.x reference prefix and run `ast.parse()` before launching `blender --background`.
- **Reuse anchor frames for character consistency**: Independent image calls vary facial geometry across frames; lock character continuity by compositing a single reference still as a texture-mapped plane with camera interpolation.

> [!TIP]
> **Deployment Checklist**

- [ ] Commit generated Blender scripts with explicit model & date headers for auditability
- [ ] Persist Stage 1 storyboard JSON traces for reproducible A/B testing
- [ ] Verify monthly multi-stage budgets with the [Token Cost Calculator](https://chipperai.com/en/tools/cost-calculator/) and test prompts live in [ChipperAI Studio](https://chipperai.com/en/studio/)

ChipperAI tracks upstream releases automatically; until GPT-6.3 Astra syncs into the active 451-model catalog, `gpt-6.1-sol` + `gpt-6-luna` deliver the exact same orchestrated workflow today at transparent 1:6.7 pricing.
