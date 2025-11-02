# FPicture

A modern PySide6 GUI application for managing photos with personal information.

## Features

- **Photo Management**: Load and display photos with support for multiple image formats (PNG, JPG, JPEG, BMP, GIF)
- **Personal Information**: Input fields for surname, first name, and patronymic
- **Collapsible Interface**: Toggle button (arrow) to show/hide the personal information section
- **Data Persistence**: Automatic saving and loading of data in JSON format
- **Modern Design**: Clean black and purple color scheme with minimalist interface
- **Auto-save**: Data is automatically saved when the application is closed

## Requirements

- Python 3.8+
- PySide6

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd FPicture
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the application:
```bash
python main.py
```

Or make it executable and run directly:
```bash
chmod +x main.py
./main.py
```

## Application Interface

The application window consists of two main sections:

### Left Section - Photo Display
- Displays the loaded photo
- "Load Photo" button to select and load an image
- "Clear Photo" button to remove the current photo

### Right Section - Personal Information
- Collapsible frame with toggle button (arrow)
- Input fields for:
  - Surname
  - First Name
  - Patronymic
- "Save Data" button to manually save information
- Status label showing operation results

## Data Storage

The application stores data in `fpicture_data.json` file in the same directory as the application. This file includes:
- Personal information (surname, name, patronymic)
- Photo file path
- UI state (collapsed/expanded)

Data is automatically saved when the application is closed and restored when reopened.

## Color Scheme

- **Primary Background**: Black (#000000)
- **Secondary Background**: Dark Gray (#1a1a1a, #2a2a2a)
- **Accent Color**: Purple (#8b5cf6)
- **Text**: White (#ffffff)

## License

MIT License
