"""
Writer Integration - LibreOffice Writer UNO integration
"""

import uno
import unohelper
import sys
import os
from com.sun.star.task import XJobExecutor

# Add current directory to Python path for imports
if __name__ != "__main__":
    import uno
    ctx = uno.getComponentContext()
    smgr = ctx.ServiceManager
    resolver = smgr.createInstanceWithContext("com.sun.star.uri.UriReferenceFactory", ctx)
    
# Add the extension's python directory to sys.path
script_dir = os.path.dirname(os.path.abspath(__file__))
if script_dir not in sys.path:
    sys.path.insert(0, script_dir)

# Import our LLM connector
from llm_connector import LLMConnector


class LLMWriterIntegration(unohelper.Base, XJobExecutor):
    """
    Main extension class that integrates with LibreOffice Writer
    """
    
    def __init__(self, ctx):
        """Initialize with UNO context"""
        self.ctx = ctx
        self.llm = LLMConnector(api_type="lmstudio", model="google/gemma-3-4b")
    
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
    ("com.sun.star.task.JobExecutor",),
)
