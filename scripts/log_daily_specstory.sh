#!/usr/bin/env bash
set -euo pipefail

QUESTION="$1"
ANSWER="$2"
CONTEXT="${3:-}"
BASE_DIR=".specstory"

MONTH_DIR="$BASE_DIR/$(date '+%Y-%m')"
DAY_FILE="$MONTH_DIR/$(date '+%Y-%m-%d').md"

mkdir -p "$MONTH_DIR"
NOW=$(date '+%Y-%m-%d %H:%M:%S')
cat >> "$DAY_FILE" <<EOF
### $NOW
**질문:** $QUESTION
**컨텍스트:** $CONTEXT
**답변:**

$ANSWER

---
EOF

echo "Appended entry to $DAY_FILE"
