"""Lỗi nghiệp vụ dùng chung: service ném AppError, main.py đổi thành phản hồi HTTP."""


class AppError(Exception):
    def __init__(self, status_code: int, message: str):
        super().__init__(message)
        self.status_code = status_code
        self.message = message


def not_found(message: str = "Không tìm thấy") -> AppError:
    return AppError(404, message)


def forbidden(message: str = "Bạn không có quyền thực hiện việc này") -> AppError:
    return AppError(403, message)


def unauthorized(message: str = "Chưa đăng nhập hoặc phiên đã hết hạn") -> AppError:
    return AppError(401, message)
