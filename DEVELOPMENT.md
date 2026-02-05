# LibreOffice Local LLM Extension - Development Guide

This guide provides detailed step-by-step instructions for building a LibreOffice Writer extension that integrates with local LLMs (Ollama or LMStudio).

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Understanding the Architecture](#understanding-the-architecture)
3. [Step-by-Step Implementation](#step-by-step-implementation)
4. [Building the Extension](#building-the-extension)
5. [Testing](#testing)
6. [Advanced Topics](#advanced-topics)

## Prerequisites

### System Requirements

- **LibreOffice** 7.0 or later
- **Python** 3.7+ (LibreOffice comes with Python, but you may need pip)
- **Ollama** or **LMStudio** installed and running
- Basic knowledge of:
  - Python programming
  - HTTP/REST APIs
  - XML configuration files

### Development Environment Setup

1. **Install LibreOffice SDK** (optional but recommended):
```bash
# Ubuntu/Debian
sudo apt-get install libreoffice-dev

# macOS
# SDK is included with LibreOffice installation

# Windows
# Download SDK from LibreOffice website
```

2. **Verify Python UNO Bridge**:
```python
python3 -c "import uno; print('UNO is available')"
```

If this fails, you need to use LibreOffice's Python:
```bash
# Linux
/usr/lib/libreoffice/program/python

# macOS
/Applications/LibreOffice.app/Contents/Resources/python

# Windows
C:\Program Files\LibreOffice\program\python.exe
```

## Understanding the Architecture

### Component Overview

```
┌─────────────────────────────────────────────────┐
│          LibreOffice Writer                      │
│  ┌───────────────────────────────────────┐      │
│  │    Extension UI (Menu/Toolbar)        │      │
│  └──────────────┬────────────────────────┘      │
│                 │                                │
│  ┌──────────────▼────────────────────────┐      │
│  │   Python UNO Component                │      │
│  │  - Get selected text                  │      │
│  │  - Insert generated text              │      │
│  └──────────────┬────────────────────────┘      │
└─────────────────┼──────────────────────────────┘
                  │ HTTP Request
    ┌─────────────▼─────────────┐
    │   Local LLM Server         │
    │   (Ollama or LMStudio)     │
    │   Port: 11434 or 1234      │
    └───────────────────────────┘
```

### Data Flow

1. User selects text in LibreOffice Writer
2. User clicks menu item or toolbar button
3. Extension gets selected text via UNO API
4. Extension sends text to local LLM via HTTP
5. LLM processes and returns response
6. Extension inserts response at cursor position

## Step-by-Step Implementation

### Step 1: Create Extension Directory Structure

```bash
mkdir -p extension/META-INF
mkdir -p extension/python
mkdir -p extension/icons
mkdir -p extension/dialogs
```

### Step 2: Create LLM Connector

Create `extension/python/llm_connector.py`:

```python
"""
LLM Connector - Handles communication with local LLM servers
Supports both Ollama and LMStudio
"""

import urllib.request
import urllib.error
import json


class LLMConnector:
    """Connector for local LLM services"""
    
    def __init__(self, api_type="ollama", base_url=None, model="llama3.2"):
        """
        Initialize LLM connector
        
        Args:
            api_type: Either "ollama" or "lmstudio"
            base_url: Base URL for the API (optional)
            model: Model name to use
        """
        self.api_type = api_type
        self.model = model
        
        # Set default URLs based on API type
        if base_url is None:
            if api_type == "ollama":
                self.base_url = "http://localhost:11434"
            elif api_type == "lmstudio":
                self.base_url = "http://localhost:1234"
            else:
                raise ValueError(f"Unknown API type: {api_type}")
        else:
            self.base_url = base_url
    
    def generate(self, prompt, stream=False):
        """
        Generate text completion
        
        Args:
            prompt: Text prompt for the model
            stream: Whether to stream the response
            
        Returns:
            Generated text or generator for streaming
        """
        if self.api_type == "ollama":
            return self._generate_ollama(prompt, stream)
        elif self.api_type == "lmstudio":
            return self._generate_lmstudio(prompt)
    
    def _generate_ollama(self, prompt, stream=False):
        """Generate using Ollama API"""
        url = f"{self.base_url}/api/generate"
        data = {
            "model": self.model,
            "prompt": prompt,
            "stream": stream
        }
        
        try:
            request = urllib.request.Request(
                url,
                data=json.dumps(data).encode('utf-8'),
                headers={'Content-Type': 'application/json'}
            )
            
            with urllib.request.urlopen(request, timeout=30) as response:
                if stream:
                    # Return generator for streaming
                    def stream_generator():
                        for line in response:
                            if line:
                                chunk = json.loads(line.decode('utf-8'))
                                if 'response' in chunk:
                                    yield chunk['response']
                                if chunk.get('done', False):
                                    break
                    return stream_generator()
                else:
                    # Return complete response
                    result = json.loads(response.read().decode('utf-8'))
                    return result.get('response', '')
        
        except urllib.error.URLError as e:
            raise ConnectionError(f"Failed to connect to Ollama: {e}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid response from Ollama: {e}")
    
    def _generate_lmstudio(self, prompt):
        """Generate using LMStudio API (OpenAI-compatible)"""
        url = f"{self.base_url}/v1/chat/completions"
        data = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": -1
        }
        
        try:
            request = urllib.request.Request(
                url,
                data=json.dumps(data).encode('utf-8'),
                headers={'Content-Type': 'application/json'}
            )
            
            with urllib.request.urlopen(request, timeout=30) as response:
                result = json.loads(response.read().decode('utf-8'))
                return result['choices'][0]['message']['content']
        
        except urllib.error.URLError as e:
            raise ConnectionError(f"Failed to connect to LMStudio: {e}")
        except (json.JSONDecodeError, KeyError) as e:
            raise ValueError(f"Invalid response from LMStudio: {e}")
    
    def chat(self, messages):
        """
        Have a chat conversation
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            
        Returns:
            Response text
        """
        if self.api_type == "ollama":
            return self._chat_ollama(messages)
        elif self.api_type == "lmstudio":
            return self._chat_lmstudio(messages)
    
    def _chat_ollama(self, messages):
        """Chat using Ollama API"""
        url = f"{self.base_url}/api/chat"
        data = {
            "model": self.model,
            "messages": messages,
            "stream": False
        }
        
        try:
            request = urllib.request.Request(
                url,
                data=json.dumps(data).encode('utf-8'),
                headers={'Content-Type': 'application/json'}
            )
            
            with urllib.request.urlopen(request, timeout=30) as response:
                result = json.loads(response.read().decode('utf-8'))
                return result['message']['content']
        
        except urllib.error.URLError as e:
            raise ConnectionError(f"Failed to connect to Ollama: {e}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid response from Ollama: {e}")
    
    def _chat_lmstudio(self, messages):
        """Chat using LMStudio API"""
        return self._generate_lmstudio(messages[-1]['content'])
    
    def test_connection(self):
        """Test if the LLM server is reachable"""
        try:
            if self.api_type == "ollama":
                # Test Ollama connection
                url = f"{self.base_url}/api/tags"
                with urllib.request.urlopen(url, timeout=5) as response:
                    return True
            elif self.api_type == "lmstudio":
                # Test LMStudio connection
                url = f"{self.base_url}/v1/models"
                with urllib.request.urlopen(url, timeout=5) as response:
                    return True
        except:
            return False


# Example usage
if __name__ == "__main__":
    # Test Ollama
    connector = LLMConnector(api_type="ollama", model="llama3.2")
    
    if connector.test_connection():
        print("Connected to Ollama!")
        response = connector.generate("Why is the sky blue?")
        print("Response:", response)
    else:
        print("Failed to connect to Ollama")
```

### Step 3: Create Writer Integration

Create `extension/python/writer_integration.py`:

```python
"""
Writer Integration - LibreOffice Writer UNO integration
"""

import uno
import unohelper
from com.sun.star.task import XJobExecutor

# Import our LLM connector
from llm_connector import LLMConnector


class LLMWriterIntegration(unohelper.Base, XJobExecutor):
    """
    Main extension class that integrates with LibreOffice Writer
    """
    
    def __init__(self, ctx):
        """Initialize with UNO context"""
        self.ctx = ctx
        self.llm = LLMConnector(api_type="ollama", model="llama3.2")
    
    def trigger(self, args):
        """
        Called when menu item or toolbar button is clicked
        
        Args:
            args: Command arguments (e.g., "generate", "summarize")
        """
        if args == "generate":
            self.generate_text()
        elif args == "summarize":
            self.summarize_text()
        elif args == "improve":
            self.improve_text()
        else:
            self.show_message(f"Unknown command: {args}")
    
    def get_desktop(self):
        """Get LibreOffice desktop object"""
        smgr = self.ctx.ServiceManager
        return smgr.createInstanceWithContext("com.sun.star.frame.Desktop", self.ctx)
    
    def get_current_document(self):
        """Get currently active document"""
        desktop = self.get_desktop()
        return desktop.getCurrentComponent()
    
    def get_selected_text(self):
        """Get currently selected text in the document"""
        doc = self.get_current_document()
        if doc is None:
            return ""
        
        controller = doc.getCurrentController()
        selection = controller.getSelection()
        
        if selection and selection.getCount() > 0:
            return selection.getByIndex(0).getString()
        return ""
    
    def insert_text(self, text):
        """Insert text at current cursor position"""
        doc = self.get_current_document()
        if doc is None:
            return
        
        controller = doc.getCurrentController()
        cursor = controller.getViewCursor()
        cursor.setString(text)
    
    def replace_selection(self, new_text):
        """Replace currently selected text with new text"""
        doc = self.get_current_document()
        if doc is None:
            return
        
        controller = doc.getCurrentController()
        selection = controller.getSelection()
        
        if selection and selection.getCount() > 0:
            text_range = selection.getByIndex(0)
            text_range.setString(new_text)
    
    def show_message(self, message, title="LLM Extension"):
        """Show a message box to the user"""
        toolkit = self.ctx.ServiceManager.createInstance("com.sun.star.awt.Toolkit")
        
        if toolkit:
            msgbox = toolkit.createMessageBox(
                None,
                uno.Enum("com.sun.star.awt.MessageBoxType", "INFOBOX"),
                1,  # OK button
                title,
                message
            )
            msgbox.execute()
    
    def generate_text(self):
        """Generate text based on selected prompt"""
        selected = self.get_selected_text()
        
        if not selected:
            self.show_message("Please select text to use as a prompt")
            return
        
        # Test connection first
        if not self.llm.test_connection():
            self.show_message(
                "Cannot connect to LLM server.\n"
                "Please ensure Ollama or LMStudio is running."
            )
            return
        
        try:
            # Show progress (in real implementation, use a progress dialog)
            self.show_message("Generating text... This may take a moment.")
            
            # Generate completion
            response = self.llm.generate(selected)
            
            # Insert after selection
            self.insert_text("\n\n" + response)
            
        except Exception as e:
            self.show_message(f"Error generating text: {str(e)}")
    
    def summarize_text(self):
        """Summarize selected text"""
        selected = self.get_selected_text()
        
        if not selected:
            self.show_message("Please select text to summarize")
            return
        
        if not self.llm.test_connection():
            self.show_message("Cannot connect to LLM server")
            return
        
        try:
            prompt = f"Please provide a concise summary of the following text:\n\n{selected}"
            summary = self.llm.generate(prompt)
            
            # Insert summary after selection
            self.insert_text("\n\nSummary:\n" + summary)
            
        except Exception as e:
            self.show_message(f"Error summarizing text: {str(e)}")
    
    def improve_text(self):
        """Improve selected text (grammar, style, clarity)"""
        selected = self.get_selected_text()
        
        if not selected:
            self.show_message("Please select text to improve")
            return
        
        if not self.llm.test_connection():
            self.show_message("Cannot connect to LLM server")
            return
        
        try:
            prompt = (
                f"Please improve the following text for better grammar, style, and clarity. "
                f"Return only the improved version without explanations:\n\n{selected}"
            )
            improved = self.llm.generate(prompt)
            
            # Replace selection with improved text
            self.replace_selection(improved)
            
        except Exception as e:
            self.show_message(f"Error improving text: {str(e)}")


# Extension registration
def createInstance(ctx):
    """Factory function to create extension instance"""
    return LLMWriterIntegration(ctx)


# UNO component registration
g_ImplementationHelper = unohelper.ImplementationHelper()
g_ImplementationHelper.addImplementation(
    createInstance,
    "com.example.LLMWriterIntegration",
    ("com.sun.star.task.Job",),
)
```

### Step 4: Create Extension Manifest

Create `extension/META-INF/manifest.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<manifest:manifest xmlns:manifest="http://openoffice.org/2001/manifest">
  <!-- Python implementation -->
  <manifest:file-entry 
    manifest:media-type="application/vnd.sun.star.uno-component;type=Python"
    manifest:full-path="python/writer_integration.py"/>
  
  <!-- Configuration data -->
  <manifest:file-entry 
    manifest:media-type="application/vnd.sun.star.configuration-data"
    manifest:full-path="Addons.xcu"/>
</manifest:manifest>
```

### Step 5: Create Extension Description

Create `extension/description.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<description xmlns="http://openoffice.org/extensions/description/2006"
             xmlns:d="http://openoffice.org/extensions/description/2006"
             xmlns:xlink="http://www.w3.org/1999/xlink">
  
  <identifier value="com.example.llm-writer-integration"/>
  
  <version value="0.1.0"/>
  
  <display-name>
    <name lang="en">Local LLM Writer Integration</name>
  </display-name>
  
  <extension-description>
    <src xlink:href="description-en.txt" lang="en"/>
  </extension-description>
  
  <dependencies>
    <d:LibreOffice-minimal-version value="7.0" d:name="LibreOffice 7.0"/>
  </dependencies>
  
  <publisher>
    <name xlink:href="https://github.com/yourname/llm-writer" lang="en">Your Name</name>
  </publisher>
  
</description>
```

Create `extension/description-en.txt`:

```
Integrates local LLM capabilities (Ollama or LMStudio) into LibreOffice Writer.
Features include text generation, summarization, and text improvement.
```

### Step 6: Create Menu Configuration

Create `extension/Addons.xcu`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<oor:component-data 
  xmlns:oor="http://openoffice.org/2001/registry"
  xmlns:xs="http://www.w3.org/2001/XMLSchema"
  oor:name="Addons" 
  oor:package="org.openoffice.Office">
  
  <node oor:name="AddonUI">
    <!-- Office Menu Bar -->
    <node oor:name="OfficeMenuBar">
      <node oor:name="com.example.llm" oor:op="replace">
        <prop oor:name="Title" oor:type="xs:string">
          <value xml:lang="en-US">LLM Tools</value>
        </prop>
        <prop oor:name="Target" oor:type="xs:string">
          <value>_self</value>
        </prop>
        <node oor:name="Submenu">
          <!-- Generate Text -->
          <node oor:name="m1" oor:op="replace">
            <prop oor:name="URL" oor:type="xs:string">
              <value>service:com.example.LLMWriterIntegration?generate</value>
            </prop>
            <prop oor:name="Title" oor:type="xs:string">
              <value xml:lang="en-US">Generate Completion</value>
            </prop>
            <prop oor:name="Target" oor:type="xs:string">
              <value>_self</value>
            </prop>
          </node>
          
          <!-- Summarize Text -->
          <node oor:name="m2" oor:op="replace">
            <prop oor:name="URL" oor:type="xs:string">
              <value>service:com.example.LLMWriterIntegration?summarize</value>
            </prop>
            <prop oor:name="Title" oor:type="xs:string">
              <value xml:lang="en-US">Summarize Text</value>
            </prop>
            <prop oor:name="Target" oor:type="xs:string">
              <value>_self</value>
            </prop>
          </node>
          
          <!-- Improve Text -->
          <node oor:name="m3" oor:op="replace">
            <prop oor:name="URL" oor:type="xs:string">
              <value>service:com.example.LLMWriterIntegration?improve</value>
            </prop>
            <prop oor:name="Title" oor:type="xs:string">
              <value xml:lang="en-US">Improve Text</value>
            </prop>
            <prop oor:name="Target" oor:type="xs:string">
              <value>_self</value>
            </prop>
          </node>
        </node>
      </node>
    </node>
  </node>
</oor:component-data>
```

## Building the Extension

### Create Build Script

Create `build.sh`:

```bash
#!/bin/bash

# Clean previous build
rm -f llm-writer-extension.oxt

# Create extension package
cd extension
zip -r ../llm-writer-extension.oxt * -x "*.pyc" -x "__pycache__/*"
cd ..

echo "Extension packaged as: llm-writer-extension.oxt"
```

Make it executable:

```bash
chmod +x build.sh
```

### Build the Extension

```bash
./build.sh
```

## Testing

### 1. Install the Extension

1. Open LibreOffice Writer
2. Go to Tools → Extension Manager
3. Click "Add"
4. Select `llm-writer-extension.oxt`
5. Click "Accept" on license (if any)
6. Restart LibreOffice

### 2. Verify Installation

- Check if "LLM Tools" menu appears
- Menu should contain:
  - Generate Completion
  - Summarize Text
  - Improve Text

### 3. Test Features

**Test Generate Completion:**
1. Type: "The benefits of exercise include"
2. Select the text
3. Click LLM Tools → Generate Completion
4. Wait for response

**Test Summarize:**
1. Paste a long paragraph
2. Select it
3. Click LLM Tools → Summarize Text

**Test Improve:**
1. Type text with grammar errors
2. Select it
3. Click LLM Tools → Improve Text

### 4. Debug Issues

If something doesn't work:

1. Check LibreOffice console output
2. Verify Ollama/LMStudio is running
3. Test API manually with curl
4. Check extension is enabled in Extension Manager
5. Look for Python errors in LibreOffice logs

**Find logs:**
- Linux: `~/.config/libreoffice/4/user/logs/`
- macOS: `~/Library/Application Support/LibreOffice/4/user/logs/`
- Windows: `%APPDATA%\LibreOffice\4\user\logs\`

## Advanced Topics

### Adding Configuration Options

Create `Options.xcu` for settings dialog:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<oor:component-data xmlns:oor="http://openoffice.org/2001/registry">
  <node oor:name="Nodes">
    <node oor:name="com.example.llm.Settings" oor:op="fuse">
      <prop oor:name="Label">
        <value xml:lang="en-US">LLM Settings</value>
      </prop>
      <node oor:name="Leaves">
        <node oor:name="com.example.llm.Options" oor:op="fuse">
          <prop oor:name="Id">
            <value>com.example.llm</value>
          </prop>
          <prop oor:name="Label">
            <value xml:lang="en-US">LLM Configuration</value>
          </prop>
          <prop oor:name="OptionsPage">
            <value>%origin%/dialogs/options.xdl</value>
          </prop>
        </node>
      </node>
    </node>
  </node>
</oor:component-data>
```

### Streaming Responses

To show progress while generating:

```python
def generate_with_progress(self, prompt):
    """Generate with streaming progress updates"""
    doc = self.get_current_document()
    controller = doc.getCurrentController()
    cursor = controller.getViewCursor()
    
    # Insert placeholder
    start_pos = cursor.getStart()
    cursor.setString("\n\n[Generating...]")
    
    try:
        # Stream response
        full_response = ""
        for chunk in self.llm.generate(prompt, stream=True):
            full_response += chunk
            # Update text in real-time
            cursor.setString("\n\n" + full_response)
    except Exception as e:
        cursor.setString(f"\n\nError: {str(e)}")
```

### Error Handling

Implement robust error handling:

```python
import traceback

def safe_trigger(self, args):
    """Wrapper with comprehensive error handling"""
    try:
        self.trigger(args)
    except ConnectionError as e:
        self.show_message(
            "Connection Error:\n"
            "Cannot reach LLM server.\n\n"
            "Please check:\n"
            "- Ollama or LMStudio is running\n"
            "- Server is on correct port\n"
            "- No firewall blocking connection",
            "Connection Error"
        )
    except ValueError as e:
        self.show_message(
            f"Invalid Response:\n{str(e)}",
            "Response Error"
        )
    except Exception as e:
        # Log full traceback for debugging
        error_msg = f"Unexpected error:\n{str(e)}\n\n{traceback.format_exc()}"
        self.show_message(error_msg, "Error")
```

### Adding Icons

Add custom icons for menu items:

1. Create icon files (PNG, 16x16 and 26x26):
   - `icons/generate_16.png`
   - `icons/generate_26.png`

2. Update Addons.xcu:

```xml
<node oor:name="m1" oor:op="replace">
  <!-- ... other properties ... -->
  <prop oor:name="ImageIdentifier" oor:type="xs:string">
    <value>%origin%/icons/generate_16.png</value>
  </prop>
</node>
```

### Internationalization

Add multiple languages:

```xml
<!-- In Addons.xcu -->
<prop oor:name="Title" oor:type="xs:string">
  <value xml:lang="en-US">Generate Completion</value>
  <value xml:lang="de">Text Vervollständigen</value>
  <value xml:lang="fr">Générer du Texte</value>
</prop>
```

### Performance Optimization

1. **Cache LLM connection**:
```python
class LLMWriterIntegration:
    _llm_instance = None
    
    @property
    def llm(self):
        if self._llm_instance is None:
            self._llm_instance = LLMConnector()
        return self._llm_instance
```

2. **Use threading for long operations**:
```python
import threading

def generate_async(self, prompt):
    def worker():
        response = self.llm.generate(prompt)
        self.insert_text(response)
    
    thread = threading.Thread(target=worker)
    thread.daemon = True
    thread.start()
```

## Next Steps

1. **Add More Features**:
   - Translation
   - Style transformation
   - Grammar checking
   - Content expansion

2. **Improve UI**:
   - Add toolbar buttons
   - Create configuration dialog
   - Show progress bars

3. **Enhance LLM Integration**:
   - Support more models
   - Add conversation history
   - Implement prompt templates

4. **Package for Distribution**:
   - Add proper licensing
   - Create user documentation
   - Set up automatic updates

## Resources

- [LibreOffice Developer's Guide](https://wiki.documentfoundation.org/Documentation/DevGuide)
- [PyUNO Documentation](https://wiki.openoffice.org/wiki/Python)
- [Ollama API Docs](https://github.com/ollama/ollama/blob/main/docs/api.md)
- [Example Extensions](https://extensions.libreoffice.org/)

## Troubleshooting Common Issues

### Extension Won't Load

**Problem**: Extension installs but doesn't appear in menu

**Solutions**:
- Check XML syntax in all config files
- Verify component registration in manifest.xml
- Restart LibreOffice completely
- Check for Python import errors

### Can't Connect to LLM

**Problem**: "Cannot connect to LLM server" message

**Solutions**:
- Verify service is running: `curl http://localhost:11434/api/tags`
- Check firewall settings
- Try different port if changed from default
- Verify model is pulled: `ollama list`

### Python Import Errors

**Problem**: Extension fails with import errors

**Solutions**:
- Ensure all Python files are in the extension
- Check Python path configuration
- Use LibreOffice's Python environment
- Verify UNO bindings are available

### Menu Not Appearing

**Problem**: "LLM Tools" menu doesn't show

**Solutions**:
- Check Addons.xcu syntax
- Verify manifest.xml lists Addons.xcu
- Look for XML validation errors
- Try Tools → Customize → Menus manually

This guide should give you everything you need to build a functional LibreOffice extension with local LLM integration!
