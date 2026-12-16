# Ứng dụng Sổ tay tài chính gia đình

Web App (PWA) giúp hộ gia đình có phòng cho thuê quản lý **tiền phòng trọ** và **chi tiêu gia đình** ở cùng một chỗ.
Yêu cầu chi tiết: `docs/BA.md`, `docs/SRS.md` (bản Word gốc: `docs/goc/`). Thứ tự làm: `docs/PHAN-CONG.md`. Kế hoạch và tiến độ: `plans/plan.md`.

## Công nghệ
| Phần | Công nghệ |
|---|---|
| Giao diện | Next.js (React, TypeScript, Tailwind) – PWA |
| Máy chủ | Python FastAPI, Pydantic, SQLAlchemy 2, Alembic |
| Cơ sở dữ liệu | PostgreSQL 16 |
| Thanh toán | VietQR; cổng đối soát SePay hoặc Casso |
| Triển khai | Docker |

## Cấu trúc thư mục
```
Ung-Dung-So-Tay/
├─ AGENTS.md                # Luật dự án cho mọi AI và cho người (file gốc)
├─ CLAUDE.md                # @AGENTS.md + quy trình riêng của Claude Code
├─ .claude/                 # Quyền, hooks, skills, subagent reviewer của Claude Code
├─ plans/
│  ├─ plan.md               # 14 tính năng F01..F14: trạng thái, tiến độ
│  └─ features/             # Việc chi tiết từng tính năng (tick khi xong)
├─ docs/
│  ├─ SRS.md, BA.md         # Yêu cầu (FR, NFR) và quy tắc nghiệp vụ BR-01..BR-23
│  ├─ goc/                  # Bản Word gốc của SRS, BA (chỉ lưu trữ)
│  ├─ PHAN-CONG.md          # Thứ tự làm, điểm nối giữa các tính năng
│  ├─ database/ERD.md       # Sơ đồ dữ liệu
│  └─ api/                  # Ghi chú API
├─ backend/                 # FastAPI – Router → Service → Repository → Model
│  ├─ app/
│  │  ├─ core/              # cấu hình, kết nối DB, bảo mật, tiện ích tiền
│  │  ├─ api/               # dependency dùng chung (đăng nhập, phân quyền) + gom router
│  │  ├─ routers/           # endpoint, chỉ nhận/trả schema
│  │  ├─ services/          # nghiệp vụ (BR-xx nằm ở đây)
│  │  ├─ repositories/      # truy vấn DB, luôn lọc theo household_id
│  │  ├─ models/            # bảng SQLAlchemy
│  │  └─ schemas/           # Pydantic request/response
│  ├─ alembic/versions/     # migration 0001, 0002, 0003…
│  ├─ scripts/              # seed dữ liệu nhà mẫu
│  └─ tests/                # unit (công thức tiền), api (phân quyền), integration (Postgres thật)
├─ frontend/                # Next.js PWA (đọc frontend/AGENTS.md trước khi sửa)
│  └─ src/
│     ├─ app/               # các trang: dang-nhap, chu-nha, nguoi-thue, quan-tri
│     ├─ components/        # UI dùng chung (chữ ≥ 16px, nút ≥ 44px)
│     ├─ features/          # mỗi tính năng: api.ts + components + styles
│     ├─ lib/               # gọi API, định dạng tiền, kiểm tra ô nhập
│     └─ styles/            # CSS dùng chung
├─ .github/                 # CI (lint, test có Postgres, build), mẫu Pull Request
└─ docker-compose.yml
```

## Làm việc với Claude Code
- Mở thư mục gốc bằng Claude Code (VS Code hoặc terminal). Claude tự đọc `CLAUDE.md` → `AGENTS.md`.
- Bắt đầu tính năng: `/lap-plan F07` → duyệt kế hoạch → "làm theo kế hoạch".
- Xong phần việc: `/mo-pr` (chạy kiểm tra, subagent `reviewer` soát luật, cập nhật `plans/`, tạo PR vào `develop`).
- Hooks tự chạy `ruff` sau mỗi lần sửa file Python và chạy test nhanh trước khi Claude báo xong.

## Chạy thử trên máy
1. Cài Docker Desktop.
2. Sao chép `.env.example` thành `.env`, sửa mật khẩu nếu cần.
3. `docker compose up --build`
4. Mở API: http://localhost:8000/docs · Giao diện: http://localhost:3000

Chạy riêng backend (không Docker):
```
cd backend
python -m venv .venv && .venv\Scripts\activate      # Windows
pip install -r requirements-dev.txt
alembic upgrade head
uvicorn app.main:app --reload
pytest
```
Chạy riêng frontend:
```
cd frontend
npm install
npm run dev
```
