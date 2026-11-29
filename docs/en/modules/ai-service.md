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
1. **Report Triage (PhoBERT Multi-Task)**: Reads citizen reports to immediately determine the responsible unit (*Infrastructure*, *Environment*, *Transport*...), urgency level, and nearby GPS duplicates.
2. **Voice Recognition (Wav2Vec2 ASR)**: Citizens simply tap the mic and speak; AI transcribes Vietnamese speech to text and pre-fills the report title and category.
</div>

---

## 1. Two Core AI Engines

### 1.1. PhoBERT Multi-Task (`vinai/phobert-base-v2`)
Instead of running 3 separate models that consume extra RAM/GPU, the service runs **1 shared PhoBERT backbone** (pre-trained on 20GB of Vietnamese text) attached to **3 parallel output heads**:

| Output Head | Task | Returned Output |
| --- | --- | --- |
| **Head 1 · Unit Triage** | Classifies 12 civic incident categories and maps them to 4 units | `infrastructure` (Infrastructure & lighting), `environment` (Environment & trees), `transport` (Traffic), `intake` (General intake) |
| **Head 2 · Urgency Level** | Detects hazardous incidents (collapse, fire/explosion, flooding, safety risks) | `high` (Urgent), `normal` (Normal), `low` (Low) |
| **Head 3 · Duplicate Detection** | Compares semantic similarity combined with GPS **Haversine** distance & timestamp | Ranked list of similar nearby reports with `similarity` scores |

### 1.2. Vietnamese Speech Recognition (`Wav2Vec2 Vietnamese ASR`)
- Powered by **Wav2Vec2 Vietnamese** (pre-trained on 13,000 hours of Vietnamese speech, **Apache 2.0** license).
- Supports common audio formats: `WebM`, `WAV`, `MP3`, `OGG`, `M4A`.
- Includes an interactive built-in test page at the microservice root `GET /`.

---

## 2. API Endpoints in Detail

### <span class="oc-method oc-get">GET</span> `/health`
Checks whether models are loaded and whether inference runs on `cuda` (GPU) or `cpu`.

```json
{
  "status": "ok",
  "service": "opencity-ai",
  "ai_model": "phobert-base-v2-multitask",
  "model_version": "phobert-base-v2-multitask-civic"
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
      "model_version": "phobert-base-v2-multitask-civic",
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

### <span class="oc-method oc-post">POST</span> `/api/opencity/reports/voice-transcribe`
Accepts an `audio` file and returns the transcribed Vietnamese text along with a suggested short title, category, and urgency level.

---

## 3. Standalone Run & Testing

=== "Python (GPU CUDA / CPU)"

    ```bash
    cd opencity-ai
    python -m venv .venv
    source .venv/bin/activate  # Or .venv\Scripts\activate on Windows
    pip install -r requirements.txt -r requirements-dev.txt
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    ```

=== "Docker"

    ```bash
    cd opencity-ai
    docker build -t opencity-ai .
    docker run -d -p 8000:8000 --name opencity-ai opencity-ai
    ```

=== "Tests & License Audit"

    ```bash
    python -m pytest -q
    python scripts/check_direct_licenses.py
    ```
