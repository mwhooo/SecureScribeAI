# LibreOffice Local LLM Extension

A LibreOffice Writer extension that integrates with local LLMs running on LMStudio or Ollama.

## Overview

This project demonstrates how to create a LibreOffice extension that can communicate with locally-running Large Language Models (LLMs) such as those provided by LMStudio or Ollama. This allows you to add AI-powered features to LibreOffice Writer without relying on cloud-based services.

**Recommended:** LMStudio offers excellent developer tools, a user-friendly GUI, and superior debugging capabilities, making it ideal for development and testing.

## Key Features

- **Local LLM Integration**: Connect to Ollama or LMStudio running on localhost
- **Privacy-Focused**: All processing happens locally on your machine
- **Python-based**: Uses Python with the UNO API for LibreOffice extension development
- **Simple HTTP API**: Uses standard REST API calls to communicate with LLMs

## Prerequisites

### Required Software

1. **LibreOffice** (7.0 or later recommended)
2. **Python 3.7+** (with LibreOffice's Python environment)
3. Either:
   - **LMStudio** ([https://lmstudio.ai](https://lmstudio.ai)) - **Recommended!** GUI-based with excellent developer tools, model browser, and debugging features
   - **Ollama** ([https://ollama.ai](https://ollama.ai)) - Command-line focused, easy to install and use

### Installing LMStudio (Recommended)

1. Download from [https://lmstudio.ai](https://lmstudio.ai)
2. Install the application for your platform (Windows/Mac/Linux)
3. Launch LMStudio
4. Browse and download models from the built-in model browser (e.g., Google Gemma, Qwen, Llama)
5. Load a model and enable the local server (defaults to http://localhost:1234)
6. Access the **Developer** tab for API testing and monitoring

**Why LMStudio?**
- Visual interface for model management
- Built-in API testing and request monitoring
- Real-time token usage and performance metrics
- OpenAI-compatible API (easy to integrate)
- No command-line required

### Installing Ollama

```bash
# Linux
curl -fsSL https://ollama.com/install.sh | sh

# macOS
brew install ollama

# Windows
# Download installer from https://ollama.com/download
```

After installation, pull a model:

```bash
ollama pull llama3.2
# or
ollama pull mistral
```

## Project Structure

```
LibreWriterLocalLLM/
├── README.md                    # This file
├── DEVELOPMENT.md               # Detailed development guide
├── extension/                   # Extension source code
│   ├── META-INF/
│   │   └── manifest.xml        # Extension manifest
│   ├── description.xml         # Extension metadata
│   ├── Addons.xcu              # Menu/toolbar configuration
│   ├── python/                 # Python implementation
│   │   ├── llm_connector.py    # LLM API client
│   │   └── writer_integration.py # LibreOffice integration
│   └── icons/                  # Extension icons
├── examples/                    # Example scripts
└── tests/                      # Test scripts
```

## Quick Start

### 1. Start Your Local LLM

**For LMStudio (Recommended):**
- Open LMStudio
- Load a model from your downloaded collection (e.g., Google Gemma 3 4B, Qwen 2.5)
- Click the "Local Server" tab on the left sidebar
- Click "Start Server" (runs on http://localhost:1234 by default)
- Use the Developer tab to test API calls and monitor requests

**For Ollama:**
```bash
ollama serve
# In another terminal:
ollama run llama3.2
```

### 2. Test the LLM Connection

```bash
# Test Ollama
curl http://localhost:11434/api/generate -d '{
  "model": "llama3.2",
  "prompt": "Hello!",
  "stream": false
}'

# Test LMStudio
curl http://localhost:1234/v1/chat/completions -H "Content-Type: application/json" -d '{
  "messages": [{"role": "user", "content": "Hello!"}],
  "model": "local-model"
}'
```

## Local LLM APIs

### LMStudio API (Recommended)

LMStudio provides an OpenAI-compatible REST API on `http://localhost:1234` with excellent developer tools for testing and debugging.

**Chat Completion:**
```python
import requests

response = requests.post('http://localhost:1234/v1/chat/completions', json={
    "model": "google/gemma-3-4b",  # or any loaded model
    "messages": [
        {"role": "user", "content": "Hello!"}
    ],
    "temperature": 0.7,
    "max_tokens": 100
})

print(response.json()['choices'][0]['message']['content'])
```

**List Available Models:**
```python
response = requests.get('http://localhost:1234/v1/models')
models = response.json()['data']
for model in models:
    print(f"Model: {model['id']}")
```

**Pro tip:** Use LMStudio's Developer tab to see real-time API requests, token usage, and response times!

### Ollama API

Ollama provides a simple REST API on `http://localhost:11434`:

**Generate Completion (Non-streaming):**
```python
import requests
import json

response = requests.post('http://localhost:11434/api/generate', json={
    "model": "llama3.2",
    "prompt": "Why is the sky blue?",
    "stream": False
})

result = response.json()
print(result['response'])
```

**Generate Completion (Streaming):**
```python
import requests
import json

response = requests.post('http://localhost:11434/api/generate', json={
    "model": "llama3.2",
    "prompt": "Why is the sky blue?",
    "stream": True
}, stream=True)

for line in response.iter_lines():
    if line:
        chunk = json.loads(line)
        if 'response' in chunk:
            print(chunk['response'], end='', flush=True)
```

**Chat API:**
```python
response = requests.post('http://localhost:11434/api/chat', json={
    "model": "llama3.2",
    "messages": [
        {"role": "user", "content": "Hello!"}
    ],
    "stream": False
})

print(response.json()['message']['content'])
```

### LMStudio API

LMStudio is compatible with the OpenAI API format on `http://localhost:1234`:

```python
import requests

response = requests.post('http://localhost:1234/v1/chat/completions', json={
    "model": "local-model",
    "messages": [
        {"role": "user", "content": "Hello!"}
    ],
    "temperature": 0.7,
})

print(response.json()['choices'][0]['message']['content'])
```

## LibreOffice Extension Development

### Extension Structure

A LibreOffice extension (.oxt file) is essentially a ZIP file with specific structure:

```
extension.oxt/
├── META-INF/
│   └── manifest.xml          # Lists all components
├── description.xml           # Extension metadata
├── Addons.xcu               # Menu/toolbar definitions
└── python/                  # Your Python code
    └── implementation.py
```

### Key Files Explained

**1. META-INF/manifest.xml**
Lists all files and their types in the extension:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<manifest:manifest>
  <manifest:file-entry 
    manifest:media-type="application/vnd.sun.star.uno-component;type=Python"
    manifest:full-path="implementation.py"/>
  <manifest:file-entry 
    manifest:media-type="application/vnd.sun.star.configuration-data"
    manifest:full-path="Addons.xcu"/>
</manifest:manifest>
```

**2. description.xml**
Describes your extension:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<description xmlns="http://openoffice.org/extensions/description/2006"
             xmlns:d="http://openoffice.org/extensions/description/2006">
  <identifier value="com.example.llmextension"/>
  <version value="0.1.0"/>
  <display-name>
    <name lang="en">Local LLM Integration</name>
  </display-name>
  <dependencies>
    <d:LibreOffice-minimal-version value="7.0" d:name="LibreOffice 7.0"/>
  </dependencies>
</description>
```

**3. Addons.xcu**
Defines menu items and toolbars:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<oor:component-data xmlns:oor="http://openoffice.org/2001/registry">
  <node oor:name="AddonUI">
    <node oor:name="OfficeMenuBar">
      <node oor:name="com.example.llm" oor:op="replace">
        <prop oor:name="Title">
          <value xml:lang="en-US">LLM Tools</value>
        </prop>
        <node oor:name="Submenu">
          <node oor:name="m1" oor:op="replace">
            <prop oor:name="URL" oor:type="xs:string">
              <value>service:com.example.llm?generate</value>
            </prop>
            <prop oor:name="Title">
              <value xml:lang="en-US">Generate Text</value>
            </prop>
          </node>
        </node>
      </node>
    </node>
  </node>
</oor:component-data>
```

### Python UNO API Basics

The UNO (Universal Network Objects) API is how you interact with LibreOffice:

```python
import uno
from com.sun.star.uno import XComponentContext

def get_current_document():
    """Get the current LibreOffice Writer document"""
    ctx = uno.getComponentContext()
    smgr = ctx.ServiceManager
    desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    doc = desktop.getCurrentComponent()
    return doc

def get_selected_text(doc):
    """Get currently selected text in the document"""
    controller = doc.getCurrentController()
    selection = controller.getSelection()
    if selection:
        return selection.getString()
    return ""

def insert_text(doc, text):
    """Insert text at the current cursor position"""
    controller = doc.getCurrentController()
    cursor = controller.getViewCursor()
    cursor.setString(text)
```

## Development Workflow

### 1. Create Extension Structure

```bash
mkdir -p extension/META-INF
mkdir -p extension/python
```

### 2. Write Your Code

See the `extension/` directory for example implementation.

### 3. Package Extension

```bash
cd extension
zip -r ../llm-extension.oxt *
```

### 4. Install in LibreOffice

- Open LibreOffice
- Go to Tools → Extension Manager
- Click "Add" and select your .oxt file
- Restart LibreOffice

### 5. Test

- Open LibreOffice Writer
- Look for your new menu item under "LLM Tools"
- Try generating text!

## Use Cases

### 1. Text Completion
Select partial text and have the LLM complete it.

### 2. Summarization
Select a paragraph and get a summary.

### 3. Translation
Translate selected text to another language.

### 4. Style Improvement
Rewrite text in different styles (formal, casual, technical).

### 5. Grammar Check
Get suggestions for grammar and style improvements.

## Configuration

You can make the extension configurable by adding an options page:

```python
# In your extension, check configuration
import uno
from com.sun.star.beans import PropertyValue

def get_config():
    ctx = uno.getComponentContext()
    config_provider = ctx.ServiceManager.createInstance(
        "com.sun.star.configuration.ConfigurationProvider")
    
    prop = PropertyValue()
    prop.Name = "nodepath"
    prop.Value = "/com.example.llm.Settings"
    
    config = config_provider.createInstanceWithArguments(
        "com.sun.star.configuration.ConfigurationAccess",
        (prop,))
    
    return {
        'api_url': config.getPropertyValue('ApiUrl'),
        'model': config.getPropertyValue('Model'),
    }
```

## Troubleshooting

### Extension Won't Install
- Check that manifest.xml is valid XML
- Ensure all files listed in manifest.xml exist
- Check LibreOffice version compatibility

### Can't Connect to LLM
- Verify Ollama/LMStudio is running
- Check the port (11434 for Ollama, 1234 for LMStudio by default)
- Test with curl first

### Extension Menu Not Showing
- Check Addons.xcu syntax
- Restart LibreOffice completely
- Check Tools → Customize → Menus

### Python Errors
- Check LibreOffice's Python environment
- Verify import statements
- Look at LibreOffice console output

## Resources

### LibreOffice Extension Development
- [Official Developer's Guide](https://wiki.documentfoundation.org/Documentation/DevGuide)
- [Extension Documentation](https://wiki.documentfoundation.org/Documentation/DevGuide/Extensions)
- [UNO API Reference](https://api.libreoffice.org/)

### Local LLM APIs
- [Ollama API Documentation](https://github.com/ollama/ollama/blob/main/docs/api.md)
- [LMStudio Documentation](https://lmstudio.ai/docs)

### Python UNO
- [PyUNO Bridge](https://wiki.openoffice.org/wiki/Python)
- [Python-UNO Samples](https://wiki.documentfoundation.org/Macros/Python_Samples)

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

[Your chosen license]

## Acknowledgments

- LibreOffice community for excellent documentation
- Ollama team for making local LLMs accessible
- LMStudio for their user-friendly interface
