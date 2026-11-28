# OpenCity & DX-OS Documentation

Kho tài liệu kỹ thuật chính thức của dự án **OpenCity & DX-OS** (`HouHackathon-CHP`, OLP 2026), xây dựng bằng **MkDocs** và **Material for MkDocs**.

## Chạy tài liệu cục bộ (Local)

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m mkdocs serve
```

Mở trình duyệt tại `http://127.0.0.1:8000` (hoặc `--dev-addr 127.0.0.1:8002` nếu cổng `8000` đang được dùng bởi DX-OS API Gateway).

## Kiểm tra build tĩnh

```powershell
.venv\Scripts\python -m mkdocs build --strict
```

## Giấy phép

Apache License 2.0 — xem [LICENSE](LICENSE).
