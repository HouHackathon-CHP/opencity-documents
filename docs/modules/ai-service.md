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
1. **Đọc phản ánh (PhoBERT Multi-Task)**: Đọc câu chữ của người dân để biết ngay việc này thuộc đội nào (*Hạ tầng*, *Môi trường*, *Giao thông*...), có khẩn cấp không, và gần đó đã có ai báo trùng chưa.
2. **Nghe giọng nói (Wav2Vec2 ASR)**: Người dân chỉ cần bấm mic nói, AI tự chuyển thành văn bản tiếng Việt và điền sẵn tiêu đề + danh mục.
</div>

---

## 1. Hai Động cơ AI Cốt lõi

### 1.1. PhoBERT Multi-Task (`vinai/phobert-base-v2`)
Thay vì phải chạy 3 mô hình riêng lẻ tốn RAM/GPU, dịch vụ chạy **1 mô hình xương sống PhoBERT** (đã học trên 20GB văn bản tiếng Việt) gắn với **3 đầu ra (Heads)** chạy song song:

| Đầu ra (Head) | Nhiệm vụ | Kết quả trả về |
| --- | --- | --- |
| **Head 1 · Phân loại đơn vị** | Phân loại 12 nhóm sự cố dân sinh và ánh xạ về 4 đơn vị tiếp nhận | `infrastructure` (Hạ tầng & chiếu sáng), `environment` (Môi trường & cây xanh), `transport` (Giao thông), `intake` (Tiếp nhận chung) |
| **Head 2 · Mức độ khẩn cấp** | Phát hiện tình huống nguy hiểm (sập đổ, cháy nổ, ngập lụt, mất an toàn) | `high` (Khẩn cấp), `normal` (Bình thường), `low` (Thấp) |
| **Head 3 · Phát hiện trùng lặp** | So sánh ý nghĩa câu văn kết hợp khoảng cách GPS (**Haversine**) & thời gian | Danh sách các hồ sơ cũ gần giống nhất kèm điểm tương đồng (`similarity`) |

### 1.2. Nhận dạng Giọng nói Tiếng Việt (`Wav2Vec2 Vietnamese ASR`)
- Sử dụng mô hình **Wav2Vec2 Vietnamese** (tiền huấn luyện trên 13.000 giờ giọng nói tiếng Việt, giấy phép **Apache 2.0**).
- Hỗ trợ các định dạng âm thanh phổ biến: `WebM`, `WAV`, `MP3`, `OGG`, `M4A`.
- Có sẵn trang thử nghiệm trực quan ngay tại đường dẫn gốc `GET /` của microservice.

---

## 2. Chi tiết Các API Endpoint

### <span class="oc-method oc-get">GET</span> `/health`
Kiểm tra dịch vụ đã nạp xong mô hình chưa và đang chạy bằng `cuda` (GPU) hay `cpu`.

```json
{
  "status": "ok",
  "service": "opencity-ai",
  "ai_model": "phobert-base-v2-multitask",
  "model_version": "phobert-base-v2-multitask-civic"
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
Nhận file âm thanh (`audio`), trả về văn bản tiếng Việt đã giải mã cùng tiêu đề ngắn, danh mục và mức độ khẩn cấp gợi ý.

---

## 3. Khởi chạy & Kiểm thử Độc lập

=== "Python (GPU CUDA / CPU)"

    ```bash
    cd opencity-ai
    python -m venv .venv
    source .venv/bin/activate  # Hoặc .venv\Scripts\activate trên Windows
    pip install -r requirements.txt -r requirements-dev.txt
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    ```

=== "Docker"

    ```bash
    cd opencity-ai
    docker build -t opencity-ai .
    docker run -d -p 8000:8000 --name opencity-ai opencity-ai
    ```

=== "Kiểm thử & Kiểm tra Giấy phép"

    ```bash
    python -m pytest -q
    python scripts/check_direct_licenses.py
    ```
