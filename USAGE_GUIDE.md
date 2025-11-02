# FPicture Usage Guide

## Quick Start

### Installation

1. **Install system dependencies** (if needed):
   ```bash
   # On Ubuntu/Debian
   sudo apt-get install python3-full python3-venv
   
   # On macOS (using Homebrew)
   brew install python3
   
   # On Windows
   # Download and install Python from python.org
   ```

2. **Setup the application**:
   ```bash
   ./setup.sh
   ```

3. **Run the application**:
   ```bash
   ./run.sh
   ```

   Or manually:
   ```bash
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   python main.py
   ```

## Using the Application

### 1. Loading a Photo

1. Click the **"Load Photo"** button in the left section
2. Browse and select an image file (PNG, JPG, JPEG, BMP, or GIF)
3. The photo will be displayed in the photo widget
4. The image will automatically scale to fit the widget while maintaining aspect ratio

### 2. Clearing a Photo

- Click the **"Clear Photo"** button to remove the currently displayed photo
- The widget will revert to showing the placeholder text

### 3. Entering Personal Information

In the right section, you'll find a collapsible frame labeled "Personal Information":

1. **Surname** - Enter the last name
2. **First Name** - Enter the first name
3. **Patronymic** - Enter the middle name/patronymic

All fields support Cyrillic and Latin characters.

### 4. Collapsing/Expanding the Information Panel

- Click the **arrow button** (▼ or ►) next to "Personal Information"
- The panel will collapse to save space or expand to show the input fields
- The state is remembered when you save

### 5. Saving Data

**Manual Save:**
- Click the **"Save Data"** button to save all information
- A status message will confirm the save

**Auto-Save:**
- Data is automatically saved when you close the application
- No need to manually save before closing

### 6. Data Persistence

When you restart the application:
- Your previously entered personal information will be restored
- The photo path will be restored (if the photo file still exists)
- The collapsed/expanded state will be restored

## Color Scheme

The application uses a modern dark theme:

- **Background**: Black (#000000) and dark gray shades
- **Accent**: Purple (#8b5cf6)
- **Text**: White for input, purple for labels
- **Borders**: Purple highlights

## Data Storage

All data is stored in `fpicture_data.json` in the application directory:

```json
{
  "surname": "Иванов",
  "name": "Иван",
  "patronymic": "Иванович",
  "photo_path": "/path/to/photo.jpg",
  "is_collapsed": false
}
```

## Tips

1. **Photo Files**: Keep your photo files in a stable location. If you move or delete a photo file, it won't be displayed when you restart the application.

2. **Data Backup**: The `fpicture_data.json` file contains all your information. You can back it up or copy it to preserve your data.

3. **Multiple Profiles**: If you want to manage multiple profiles, you can:
   - Manually backup/restore `fpicture_data.json`
   - Or run multiple copies of the application in different directories

4. **Keyboard Navigation**: Use Tab to navigate between input fields, and Enter to trigger buttons.

## Troubleshooting

### Application Won't Start

**Issue**: `No module named 'PySide6'`
**Solution**: Run `./setup.sh` to install dependencies

**Issue**: Display/GUI errors
**Solution**: Ensure you have a display server running (X11, Wayland, etc.)

### Photo Not Loading

**Issue**: Photo doesn't appear after loading
**Solution**: 
- Check if the file format is supported (PNG, JPG, JPEG, BMP, GIF)
- Try a different image file
- Check file permissions

### Data Not Saving

**Issue**: Data is lost after restart
**Solution**: 
- Check write permissions in the application directory
- Look for error messages in the status label
- Ensure the application closed normally (not force-killed)

## Keyboard Shortcuts

- **Tab** - Move to next input field
- **Shift+Tab** - Move to previous input field
- **Enter** - Activate focused button
- **Alt+F4** (Windows/Linux) or **Cmd+Q** (Mac) - Close application

## Development

### Running Tests

```bash
python3 test_app.py
```

### Code Structure

- `FPictureMainWindow` - Main application window
- `PhotoWidget` - Custom widget for photo display
- `CollapsibleFrame` - Collapsible container widget
- Data persistence handled via JSON

## Support

For issues, questions, or contributions, please refer to the project repository.
