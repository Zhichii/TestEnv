# TwT Chat Bot - Refactored Version

This is a refactored version of the TwT chat bot application. The original monolithic code has been split into a modular architecture for better maintainability and extensibility.

## Directory Structure

```
/workspace/
├── main_refactored.py          # Main entry point
├── getch.py                    # Cross-platform key input handling
├── translations.py             # Translation resources
├── requirements.txt            # Dependencies
├── src/                        # Source code modules
│   ├── __init__.py             # Translation module
│   ├── app.py                  # Main application class
│   ├── getch.py                # Key input handling (copied for convenience)
│   ├── models/                 # Data models
│   │   ├── __init__.py
│   │   └── message_models.py   # Message classes and conversation management
│   ├── api/                    # API and client management
│   │   ├── __init__.py
│   │   └── client_manager.py   # OpenAI client management
│   ├── ui/                     # User interface components
│   │   ├── __init__.py
│   │   ├── chat_display.py     # Chat conversation display
│   │   └── model_selector.py   # Model/provider selection UI
│   └── utils/                  # Utility functions
│       ├── __init__.py
│       └── file_utils.py       # File operations and JSON handling
```

## Key Improvements

1. **Modular Architecture**: Code is now organized into logical modules based on functionality
2. **Separation of Concerns**: Each module has a specific responsibility
3. **Better Maintainability**: Easier to understand, modify, and extend
4. **Cleaner Code**: Improved readability and structure
5. **Type Hints**: Added for better code documentation and IDE support

## Modules

### Models
- `message_models.py`: Contains all message classes (UserMsg, AssistantMsg, etc.) and conversation management logic

### API
- `client_manager.py`: Handles OpenAI API client setup and communication

### UI
- `chat_display.py`: Manages the display of chat conversations
- `model_selector.py`: Handles the interactive model/provider selection interface

### Utils
- `file_utils.py`: Provides safe JSON file loading and saving with error handling

### Main Application
- `app.py`: Orchestrates all components in a single application class

## Usage

Run the refactored application:

```bash
python main_refactored.py
```

## Dependencies

The application requires the same dependencies as the original:

- `rich==13.7.1`
- `openai==1.12.0`

Install with:

```bash
pip install -r requirements.txt
```

## Features

All original features are preserved:
- Multi-provider support
- Model selection interface
- Conversation history with branching
- Streaming responses with reasoning support
- File attachment support
- Auto-title generation
- Multiple language support