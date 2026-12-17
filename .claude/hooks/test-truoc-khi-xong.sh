#!/usr/bin/env bash
# Chạy khi Claude sắp kết thúc lượt: nếu backend có thay đổi thì chạy test nhanh.
# Test hỏng -> exit 2 để Claude phải sửa tiếp (chỉ ép một lần để tránh vòng lặp).
input=$(cat)
printf '%s' "$input" | grep -q '"stop_hook_active"[[:space:]]*:[[:space:]]*true' && exit 0
cd "$CLAUDE_PROJECT_DIR" 2>/dev/null || exit 0
git status --porcelain -- backend | grep -q '\.py$' || exit 0
cd backend || exit 0
PYTEST=pytest
if ! command -v pytest >/dev/null 2>&1; then
  for c in .venv/Scripts/pytest.exe .venv/bin/pytest; do [ -x "$c" ] && PYTEST=$c; done
fi
if out=$("$PYTEST" tests/unit tests/api -q 2>&1); then
  exit 0
fi
echo "Test backend (tests/unit, tests/api) đang hỏng. Sửa cho qua rồi mới kết thúc:" >&2
printf '%s\n' "$out" | tail -40 >&2
exit 2
