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

# Dịch vụ AI Tiếng Việt (`opencity-ai`)

<div class="oc-tldr" markdown="1">
<div class="oc-tldr-title">Hiểu nhanh trong 30 giây</div>
`opencity-ai` giúp hệ thống **đọc hiểu và nghe hiểu tiếng Việt** tự động:
1. **Đọc phản ánh (Multilingual E5 Small)**: Đọc câu chữ của người dân để biết ngay việc này thuộc đội nào (*Hạ tầng*, *Môi trường*, *Giao thông*...), mức cần chú ý, và gần đó đã có ai báo trùng chưa.
2. **Nghe giọng nói (PhoWhisper Tiny)**: Người dân bấm mic nói, AI chuyển thành văn bản tiếng Việt và gợi ý tiêu đề, danh mục.
3. **Đọc to biên nhận (VieNeu-TTS Nano)**: Khi máy chủ có GPU, dịch vụ đọc biên nhận bằng giọng tiếng Việt.
</div>

---

## 1. Ba mô hình sử dụng

### 1.1. Multilingual E5 Small (`intfloat/multilingual-e5-small`, MIT)
Chạy qua ONNX Runtime trên CPU, đã ghim revision và kiểm tra SHA-256. Mô hình mã hóa văn bản tiếng Việt thành vector (embedding) để làm ba việc:

| Việc | Cách làm | Kết quả trả về |
| --- | --- | --- |
| **Xếp hạng đơn vị** | So khớp embedding của phản ánh với nhãn và ví dụ tham chiếu | `ranked_labels`: danh sách đơn vị kèm điểm |
| **Mức cần chú ý** | Dựa trên tín hiệu trong câu chữ (`signals`) | Mức ưu tiên gợi ý cho người điều phối |
| **Phát hiện trùng lặp** | So sánh ý nghĩa câu văn, kết hợp khoảng cách GPS (**Haversine**) và thời gian | `similar`: các hồ sơ cũ gần giống kèm `similarity` |

### 1.2. Nhận dạng giọng nói (`vinai/PhoWhisper-tiny`, BSD-3-Clause)
- Mô hình PhoWhisper Tiny của VinAI, tinh chỉnh cho tiếng Việt, chạy trên CPU.
- Nhận tệp **WAV PCM** (`audio`), trả về văn bản cùng gợi ý tiêu đề, lĩnh vực, đơn vị và mức ưu tiên (do E5 tính).
- Có sẵn trang thử nghiệm tại đường dẫn gốc `GET /` của microservice.

### 1.3. Tổng hợp giọng nói (VieNeu-TTS v3 Nano, Apache-2.0)
Chỉ hoạt động với cấu hình GPU. Nhận văn bản tối đa 120 ký tự và trả WAV 24 kHz.

---

## 2. Chi tiết Các API Endpoint

### <span class="oc-method oc-get">GET</span> `/health`
Kiểm tra dịch vụ đã nạp xong model văn bản và giọng nói chưa, đang chạy bằng `cuda` hay `cpu`. Trả về 503 nếu thiếu tệp hoặc sai SHA-256.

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
Phân tích nội dung văn bản phản ánh, xếp hạng đơn vị thụ lý và đối chiếu hồ sơ trùng lặp xung quanh vị trí GPS.

=== "Dữ liệu gửi lên (Request)"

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

=== "Kết quả trả về (Response)"

    ```json
    {
      "model_version": "multilingual-e5-small-<revision>-v1",
      "ranked_labels": [
        { "label": "infrastructure", "score": 0.985 },
        { "label": "transport", "score": 0.012 },
        { "label": "environment", "score": 0.002 },
        { "label": "intake", "score": 0.001 }
      ],
      "signals": ["cột điện", "nguy hiểm"],
      "similar": [
        { "id": "rep_123", "similarity": 0.92 }
      ]
    }
    ```

### <span class="oc-method oc-post">POST</span> `/transcribe`
Nhận tệp WAV PCM (`audio`), trả về văn bản tiếng Việt đã giải mã cùng tiêu đề ngắn, danh mục và mức ưu tiên gợi ý.

### <span class="oc-method oc-post">POST</span> `/synthesize`
Nhận JSON có `text` (tối đa 120 ký tự), trả WAV tiếng Việt khi image GPU đã nạp VieNeu Nano.

Backend gọi dịch vụ với `X-Internal-Secret` và `X-DXOS-Tenant`; hãy giữ dịch vụ trong mạng nội bộ.

---

## 3. Khởi chạy & Kiểm thử Độc lập

=== "Python (CPU)"

    Cần Python 3.10 trở lên. Dịch vụ không đi kèm trọng số, phải tải về và kiểm tra SHA-256 trước khi chạy.

    ```bash
    cd opencity-ai
    python -m venv .venv
    source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    python -m scripts.fetch_embedding_model   # E5 Small
    python -m scripts.fetch_voice_model       # PhoWhisper Tiny
    uvicorn app.main:app --host 127.0.0.1 --port 8090
    ```

    Dùng cổng **8090** để không trùng gateway DX-OS (8000). Có thể đặt `OPENCITY_MODEL_DIR` và `OPENCITY_VOICE_MODEL_DIR` trước khi tải; mặc định lưu ở `~/.cache/opencity/e5-small` và `~/.cache/opencity/phowhisper-tiny`.

=== "Docker"

    Image tự tải trọng số đã ghim và kiểm tra SHA-256 lúc build. Bản mặc định chạy E5 và PhoWhisper trên CPU; `Dockerfile.gpu` thêm VieNeu Nano trên GPU.

    ```bash
    cd opencity-ai
    docker build -t opencity-ai .
    docker run -d -p 8090:8000 --name opencity-ai opencity-ai
    ```

    Trong stack Compose của DX-OS, dịch vụ này đã được nối sẵn, không cần chạy tay.

=== "Kiểm thử & Kiểm tra Giấy phép"

    ```bash
    python -m pip install -r requirements-dev.txt
    python -m pytest -q
    python scripts/check_direct_licenses.py
    ```

---

## 4. Giấy phép mô hình

| Mô hình | Vai trò | Giấy phép |
| --- | --- | --- |
| [Multilingual E5 Small](https://huggingface.co/intfloat/multilingual-e5-small) | Xếp hạng đơn vị, báo trùng | MIT |
| [PhoWhisper Tiny](https://huggingface.co/vinai/PhoWhisper-tiny) | Giọng nói sang chữ | BSD-3-Clause |
| VieNeu-TTS v3 Nano | Đọc biên nhận (GPU) | Apache-2.0 |

Mã nguồn của dịch vụ theo Apache-2.0. Nhóm không dùng PhoBERT vì giấy phép AGPL gây vướng khi phân phối. Chi tiết phiên bản và checksum nằm trong `docs/license-audit.md` của repo `opencity-ai`.
