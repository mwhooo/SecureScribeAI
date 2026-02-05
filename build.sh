#!/bin/bash

echo "Building LibreOffice Local LLM Extension..."

# Clean previous build
rm -f llm-writer-extension.oxt

# Create extension package
cd extension
zip -r ../llm-writer-extension.oxt * -x "*.pyc" -x "__pycache__/*" -x "*.DS_Store"
cd ..

echo ""
echo "✓ Extension packaged as: llm-writer-extension.oxt"
echo ""
echo "To install:"
echo "1. Open LibreOffice Writer"
echo "2. Go to Tools → Extension Manager"
echo "3. Click 'Add' and select llm-writer-extension.oxt"
echo "4. Restart LibreOffice"
echo ""
echo "Make sure Ollama or LMStudio is running before using the extension!"
