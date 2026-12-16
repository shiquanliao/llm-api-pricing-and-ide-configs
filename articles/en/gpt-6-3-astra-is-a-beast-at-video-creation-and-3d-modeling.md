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
```bash
CHIPPERAI_API_KEY=ca_live_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
CHIPPERAI_BASE_URL=https://api.chipperai.com/v1
```

**Stage 1 & 3 config** (`orchestrator_config.json`):
```json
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
```bash
curl https://api.chipperai.com/v1/chat/completions \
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
```python
import os, asyncio, httpx

async def generate_keyframe(prompt: str, idx: int):
    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(
            "https://api.chipperai.com/v1/chat/completions",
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
```bash
curl https://api.chipperai.com/v1/chat/completions \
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

ChipperAI's **IDE Config Generator** (`https://chipperai.com/en/tools/config-generator/`) exports VSCode `settings.json`, Cursor `.cursorrules`, and Zed `settings.json` with the correct base URL and model picker defaults. If you're chaining models in CI (GitHub Actions, GitLab CI), store `CHIPPERAI_API_KEY` as a secret and pass `CHIPPERAI_BASE_URL` as a build arg.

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

**Hidden cost traps:** Some aggregators inflate token counts or apply undisclosed ratio multipliers. ChipperAI's **Proxy Inflation Checker** (`https://chipperai.com/en/tools/inflation-checker/`) compares billed tokens against `tiktoken` ground truth. Run it on your first 100 requests to verify transparent 1:6.7 billing with no markup.

**Speed:** Stage 1 + 3 on `gpt-6.1-sol` average 2.8s and 4.1s per request (observed p50). Stage 2 parallelization on `gpt-6-luna` completes 12 images in ~3.5s. Blender headless render (1920×1080, 24fps, 10s = 240 frames) takes 60–120s depending on scene complexity (particle systems, subsurface scattering). FFmpeg encoding adds 2–5s. **Total pipeline: 70–135s per clip.**

## Production Lessons Learned

**1. Astra's "understanding" of slop is learned aesthetic vocabulary, not creative judgment.** The pelican-on-bicycle beat exists because thousands of training examples tagged "viral rescue" or "absurdist hero" share similar narrative arcs. When Astra writes "offensively sentimental hyper-real CGI" into an image prompt, it's retrieving a cluster of CLIP-space embeddings, not experiencing irony. This matters for brand safety: if you prompt "inspirational corporate video," you might get sincere slop instead of parody. Test tone with explicit style modifiers ("satirical," "deadpan," "motivational-speaker cadence") and validate the first 20 clips manually before scaling.

**2. Blender code synthesis fails silently on deprecated API.** Astra (and gpt-6.1-sol) occasionally generate `bpy.ops.mesh.primitive_cube_add(location=(x,y,z))` when Blender 4.0 requires `bpy.ops.mesh.primitive_cube_add()` followed by `obj.location = (x,y,z)`. The script executes without throwing, but the cube spawns at world origin. **Mitigation:** Inject a system message with Blender 4.x API examples, or run a linter (`ast.parse()` + pattern match for known deprecated calls) before invoking `blender --background`. One team saved 18 hours of debug time by validating `bpy.ops` calls against a 300-line reference doc stored as a cached prompt prefix.

**3. Image generation isn't frame-consistent.** Each `gpt-6-luna` call produces a different kitten face, even with identical prompts. Astra's clips work because Blender composites static PNGs as texture-mapped planes and interpolates camera motion—the kitten doesn't animate, the camera does. If you need character consistency (turnaround, lip-sync), you must either (a) generate a single reference image and reuse it across all frames with transform-only animation, or (b) fine-tune a LoRA on 15–30 stills of the same character and pass the LoRA identifier in every Stage 2 prompt. ChipperAI's catalog includes fine-tunable base models (`gpt-5.4`, `gpt-6-luna`), but LoRA hosting is self-serve—upload weights to your own S3 bucket and reference via URL in the `extra_body` field.

**Deployment checklist:**
- Store Blender scripts in Git with explicit `# Generated by gpt-6.1-sol on YYYY-MM-DD` headers for auditability.
- Log reasoning traces (Stage 1 JSON) to S3 or Postgres; they're gold for A/B testing narrative structures.
- Run `ffmpeg -i output.mp4 -vf "select=eq(n\,0)" -vsync vfp first_frame.png` and pass it to a CLIP-based safety classifier before publishing. Models occasionally generate off-brand or NSFW stills when prompts include ambiguous adjectives like "explicit," "raw," or "unfiltered."

ChipperAI tracks upstream model releases automatically; GPT-6.3 Astra will sync to the catalog once OpenAI finalizes API access. Until then, `gpt-6.1-sol` and `gpt-6-luna` deliver the same multi-stage orchestration pattern at transparent, inflation-free pricing. Verify your pipeline costs with the **Token Cost Calculator** (`https://chipperai.com/en/tools/cost-calculator/`) and explore pre-configured IDE snippets at `https://chipperai.com/en/tools/config-generator/`.
