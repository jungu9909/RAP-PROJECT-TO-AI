#!/usr/bin/env bash
set -euo pipefail

QUESTION="$1"
ANSWER="$2"
CONTEXT="${3:-}"
HISTORY_PATH=".specstory/history.md"

mkdir -p "$(dirname "$HISTORY_PATH")"
NOW=$(date '+%Y-%m-%d %H:%M:%S')
cat >> "$HISTORY_PATH" <<EOF
### $NOW
**질문:** $QUESTION
**컨텍스트:** $CONTEXT
**답변:**

$ANSWER

---
EOF

echo "Appended entry to $HISTORY_PATH"
