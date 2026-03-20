"""
Photonic Link Simulator - Entry point for GUI application.
"""

from .ui import PhotonicLinkSimulatorApp


def main():
    """Launch the Photonic Link Simulator application."""
    app = PhotonicLinkSimulatorApp()
    app.run()


if __name__ == "__main__":
    main()
