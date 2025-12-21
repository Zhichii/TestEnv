#!/usr/bin/env python3
"""
Refactored main entry point for the chat bot application
"""

from src.app import ChatApplication


def main():
    """Main entry point"""
    app = ChatApplication()
    app.run()


if __name__ == "__main__":
    main()