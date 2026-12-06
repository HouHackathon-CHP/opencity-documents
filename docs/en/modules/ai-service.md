<!--
  Copyright 2026 HouHackathon-CHP

  Licensed under the Apache License, Version 2.0 (the "License");
  you may not use this file except in compliance with the License.
  You may obtain a copy of the License at

      http://www.apache.org/licenses/LICENSE-2.0

  Unless required by applicable law or agreed to in writing, software
  distributed under the License is distributed on an "AS IS" BASIS,
  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
  See the License for the specific language governing permissions and
  limitations under the License.
-->

# Vietnamese AI Service (`opencity-ai`)

<div class="oc-tldr" markdown="1">
<div class="oc-tldr-title">30-Second Overview</div>
`opencity-ai` gives the platform **automated Vietnamese reading and speech understanding**:
1. **Report triage (Multilingual E5 Small)**: Reads citizen reports to determine the responsible unit (*Infrastructure*, *Environment*, *Transport*...), attention level, and nearby GPS duplicates.
2. **Speech recognition (PhoWhisper Tiny)**: Citizens tap the mic and speak; the AI transcribes Vietnamese speech and suggests a title and category.
3. **Spoken receipts (VieNeu-TTS Nano)**: On GPU hosts, the service reads receipts aloud in Vietnamese.
</div>

---

## 1. The three models

### 1.1. Multilingual E5 Small (`intfloat/multilingual-e5-small`, MIT)
Runs on CPU through ONNX Runtime, with a pinned revision and SHA-256 check. It encodes Vietnamese text into embeddings used for:

| Job | How | Returned |
| --- | --- | --- |
| **Unit ranking** | Matches the report embedding against labels and reference examples | `ranked_labels`: units with scores |
| **Attention level** | Based on signals found in the text (`signals`) | Suggested priority for the dispatcher |
| **Duplicate detection** | Semantic similarity combined with GPS distance (**Haversine**) and time | `similar`: earlier reports with `similarity` |

### 1.2. Speech recognition (`vinai/PhoWhisper-tiny`, BSD-3-Clause)
- VinAI's PhoWhisper Tiny, tuned for Vietnamese, running on CPU.
- Accepts a **WAV PCM** file (`audio`) and returns the transcript plus a suggested title, domain, unit and priority (computed by E5).
- A demo page is served at `GET /` of the microservice.

### 1.3. Speech synthesis (VieNeu-TTS v3 Nano, Apache-2.0)
GPU configuration only. Takes up to 120 characters of text and returns a 24 kHz WAV.

---

## 2. API Endpoints

### <span class="oc-method oc-get">GET</span> `/health`
Checks that the text and voice models are loaded and whether the service runs on `cuda` or `cpu`. Returns 503 if a file is missing or a SHA-256 does not match.

```json
{
  "status": "ok",
  "service": "opencity-ai",
  "device": "cpu",
  "model_version": "multilingual-e5-small-<revision>-v1",
  "voice_model_version": "phowhisper-tiny-<revision>"
}
```

### <span class="oc-method oc-post">POST</span> `/analyze`
Analyzes report text, ranks target units, and checks nearby GPS candidates for duplicates.

=== "Request Payload"

    ```json
    {
      "text": "Cột điện nghiêng nguy hiểm sắp đổ ở phố Chùa Bộc",
      "labels": ["infrastructure", "environment", "transport", "intake"],
      "examples": [],
      "candidates": [
        {
          "id": "rep_123",
          "text": "Đổ trụ điện tại Chùa Bộc",
          "latitude": 21.0078,
          "longitude": 105.8286,
          "created_at": "2026-11-14T06:00:00Z"
        }
      ],
      "latitude": 21.0080,
      "longitude": 105.8285,
      "created_at": "2026-11-14T06:30:00Z"
    }
    ```

=== "Response Payload"

    ```json
    {
      "model_version": "multilingual-e5-small-<revision>-v1",
      "ranked_labels": [
        { "label": "infrastructure", "score": 0.985 },
        { "label": "transport", "score": 0.012 },
        { "label": "environment", "score": 0.002 },
        { "label": "intake", "score": 0.001 }
      ],
      "signals": ["cột", "điện", "nguy_hiểm"],
      "similar": [
        { "id": "rep_123", "similarity": 0.92 }
      ]
    }
    ```

### <span class="oc-method oc-post">POST</span> `/transcribe`
Accepts a WAV PCM file (`audio`) and returns the transcribed Vietnamese text with a suggested short title, category, and priority.

### <span class="oc-method oc-post">POST</span> `/synthesize`
Takes JSON with `text` (max 120 characters) and returns a Vietnamese WAV when the GPU image has loaded VieNeu Nano.

The backend calls the service with `X-Internal-Secret` and `X-DXOS-Tenant`; keep it on the internal network.

---

## 3. Standalone Run & Testing

=== "Python (CPU)"

    Requires Python 3.10+. The service ships without weights; download them (SHA-256 verified) before starting.

    ```bash
    cd opencity-ai
    python -m venv .venv
    source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    python -m scripts.fetch_embedding_model   # E5 Small
    python -m scripts.fetch_voice_model       # PhoWhisper Tiny
    uvicorn app.main:app --host 127.0.0.1 --port 8090
    ```

    Port **8090** avoids a clash with the DX-OS gateway (8000). Set `OPENCITY_MODEL_DIR` and `OPENCITY_VOICE_MODEL_DIR` before downloading to change where weights are stored; defaults are `~/.cache/opencity/e5-small` and `~/.cache/opencity/phowhisper-tiny`.

=== "Docker"

    The image downloads the pinned weights and verifies SHA-256 at build time. The default image runs E5 and PhoWhisper on CPU; `Dockerfile.gpu` adds VieNeu Nano on GPU.

    ```bash
    cd opencity-ai
    docker build -t opencity-ai .
    docker run -d -p 8090:8000 --name opencity-ai opencity-ai
    ```

    The DX-OS Compose stack already wires this service in; no manual run is needed there.

=== "Tests & license check"

    ```bash
    python -m pip install -r requirements-dev.txt
    python -m pytest -q
    python scripts/check_direct_licenses.py
    ```

---

## 4. Model licenses

| Model | Role | License |
| --- | --- | --- |
| [Multilingual E5 Small](https://huggingface.co/intfloat/multilingual-e5-small) | Unit ranking, duplicates | MIT |
| [PhoWhisper Tiny](https://huggingface.co/vinai/PhoWhisper-tiny) | Speech to text | BSD-3-Clause |
| VieNeu-TTS v3 Nano | Spoken receipts (GPU) | Apache-2.0 |

The service code is Apache-2.0. The team does not use PhoBERT because its AGPL license complicates distribution. Versions and checksums are in `docs/license-audit.md` of the `opencity-ai` repo.
