# Ứng dụng Sổ tay tài chính gia đình

Web App (PWA) giúp hộ gia đình có phòng cho thuê quản lý **tiền phòng trọ** và **chi tiêu gia đình** ở cùng một chỗ.
Yêu cầu chi tiết: `docs/BA - Ung dung So tay tai chinh gia dinh.docx`, `docs/SRS - Ung dung So tay tai chinh gia dinh.docx`. Phân công nhóm: `docs/PHAN-CONG.md`.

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
├─ backend/                 # FastAPI – Router → Service → Repository → Model
│  ├─ app/
│  │  ├─ core/              # cấu hình, kết nối DB, bảo mật, tiện ích tiền
│  │  ├─ api/               # dependency dùng chung (đăng nhập, phân quyền) + gom router
│  │  ├─ routers/           # endpoint, chỉ nhận/trả schema
│  │  ├─ services/          # nghiệp vụ (BR-xx nằm ở đây)
│  │  ├─ repositories/      # truy vấn DB, luôn lọc theo household_id
│  │  ├─ models/            # bảng SQLAlchemy
│  │  └─ schemas/           # Pydantic request/response
│  ├─ alembic/              # migration
│  ├─ scripts/              # seed dữ liệu nhà mẫu
│  └─ tests/                # unit (công thức hóa đơn) + api (phân quyền)
├─ frontend/                # Next.js PWA
│  └─ src/
│     ├─ app/               # các trang: dang-nhap, chu-nha, nguoi-thue, quan-tri
│     ├─ components/        # UI dùng chung (chữ ≥ 16px, nút ≥ 44px)
│     └─ lib/               # gọi API, định dạng tiền
├─ docs/                    # BA, SRS, phân công, ERD
├─ .github/                 # CI, mẫu Pull Request, CODEOWNERS
└─ docker-compose.yml
```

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
