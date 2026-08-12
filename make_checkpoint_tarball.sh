#!/bin/bash

set -e

PROJECT_DIR="$HOME/matlab-ai-assistant"
BACKUP_DIR="$HOME"

DATE=$(date +"%Y%m%d_%H%M%S")

TARBALL="$BACKUP_DIR/matlab-ai-assistant_checkpoint_${DATE}.tar.gz"

echo "Creating checkpoint:"
echo "$TARBALL"

cd "$HOME"

tar \
--exclude="matlab-ai-assistant/.venv" \
--exclude="matlab-ai-assistant/__pycache__" \
--exclude="matlab-ai-assistant/**/*.pyc" \
--exclude="matlab-ai-assistant/.git" \
--exclude="matlab-ai-assistant/.cache" \
--exclude="matlab-ai-assistant/node_modules" \
-czvf "$TARBALL" \
matlab-ai-assistant

echo
echo "Checkpoint created:"
ls -lh "$TARBALL"

echo
echo "Contents summary:"
tar -tzf "$TARBALL" | head -40

echo
echo "Important files included:"
tar -tzf "$TARBALL" | grep -E \
"engineering_mcp_server.py|semantic_index.pkl|workflow_knowledge.json|engineering_graph.json|repository_files.json|functions.json|semantic_query.py|test_mcp_client.py" \
|| true

echo
echo "Done."

