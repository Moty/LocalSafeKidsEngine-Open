#!/usr/bin/env bash
# rename_workspace.sh
# Helper script to rename the workspace folder from 'wise-planck' to 'LocalSafeKidsEngine'
# Run this from your terminal outside the IDE sandbox:

set -e

PARENT_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
CURRENT_NAME="$(basename "$(cd "$(dirname "$0")/.." && pwd)")"
TARGET_NAME="LocalSafeKidsEngine"

echo "Current workspace directory: $PARENT_DIR/$CURRENT_NAME"

if [ "$CURRENT_NAME" = "$TARGET_NAME" ]; then
    echo "Directory is already named $TARGET_NAME. Nothing to do."
    exit 0
fi

echo "Renaming $CURRENT_NAME to $TARGET_NAME..."
cd "$PARENT_DIR"
if [ -d "$TARGET_NAME" ]; then
    echo "Error: Target directory '$TARGET_NAME' already exists in $PARENT_DIR."
    exit 1
fi

mv "$CURRENT_NAME" "$TARGET_NAME"
echo "Successfully renamed to: $PARENT_DIR/$TARGET_NAME"
echo "You can now reopen the folder '$TARGET_NAME' in your editor / IDE."
