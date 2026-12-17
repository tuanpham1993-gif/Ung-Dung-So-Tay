#!/usr/bin/env bash
# Chạy sau mỗi lần Claude sửa hoặc tạo file: định dạng và sửa lint cho file Python trong backend/.
# Không bao giờ chặn Claude (luôn exit 0); lỗi lint còn lại sẽ lộ ra ở bước kiểm tra cuối.
input=$(cat)
file=$(printf '%s' "$input" | sed -n 's/.*"file_path"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -1)
file=${file//\\\\//}
case "$file" in
  *backend/*.py) ;;
  *) exit 0 ;;
esac
cd "$CLAUDE_PROJECT_DIR/backend" 2>/dev/null || exit 0
RUFF=ruff
if ! command -v ruff >/dev/null 2>&1; then
  for c in .venv/Scripts/ruff.exe .venv/bin/ruff; do [ -x "$c" ] && RUFF=$c; done
fi
"$RUFF" format -q "$file" >/dev/null 2>&1
"$RUFF" check -q --fix "$file" >/dev/null 2>&1
exit 0
