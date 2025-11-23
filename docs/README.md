# Documentation Assets

This directory contains visual assets for the project documentation.

## Required Assets

### demo.gif
A demonstration GIF showing the complete user workflow:
1. Opening the application
2. Selecting a programming language
3. Pasting or typing code in the editor
4. Clicking "Analyze Code"
5. Viewing the results (explanation, score, risk, suggestions)

**Recommended specs:**
- Format: GIF or MP4
- Duration: 15-30 seconds
- Resolution: 1280x720 or higher
- File size: < 5MB

### screenshot-results.png
A screenshot showing the analysis results display with:
- Complexity score visualization
- Risk level with color coding (green/yellow/red)
- Plain-English explanation
- Refactoring suggestions list

**Recommended specs:**
- Format: PNG
- Resolution: 1920x1080 or higher
- Show a complete analysis result

### screenshot-editor.png (Optional)
A screenshot showing the Monaco editor with:
- Syntax-highlighted code
- Language selector dropdown
- Character counter
- Analyze button

## Creating Screenshots

### Using the Application

1. Start the application: `docker-compose up`
2. Open http://localhost:5173
3. Use a screen capture tool:
   - **macOS**: Cmd+Shift+4 (screenshot), Cmd+Shift+5 (recording)
   - **Windows**: Win+Shift+S (screenshot), Win+G (recording)
   - **Linux**: gnome-screenshot, Kazam, or SimpleScreenRecorder

### Creating the Demo GIF

**Option 1: Using LICEcap (Free, Cross-platform)**
1. Download from https://www.cockos.com/licecap/
2. Position the capture frame over the browser
3. Click "Record"
4. Perform the demo workflow
5. Click "Stop"

**Option 2: Using Kap (macOS)**
1. Download from https://getkap.co/
2. Select capture area
3. Record demo
4. Export as GIF

**Option 3: Using ScreenToGif (Windows)**
1. Download from https://www.screentogif.com/
2. Record screen
3. Edit and optimize
4. Export as GIF

**Option 4: Convert from video**
```bash
# Using ffmpeg
ffmpeg -i demo.mp4 -vf "fps=10,scale=1280:-1:flags=lanczos" -c:v gif demo.gif

# Optimize with gifsicle
gifsicle -O3 --colors 256 demo.gif -o demo-optimized.gif
```

## Placeholder Images

Until actual screenshots are created, the README references these files. The application will still work without them, but adding real screenshots significantly improves documentation quality.

## Tips for Great Screenshots

1. **Use realistic code examples** - Show actual code that demonstrates the tool's value
2. **Show clear results** - Ensure the complexity score, risk level, and suggestions are visible
3. **Use good lighting** - If showing the UI, use a clean, well-lit theme
4. **Crop appropriately** - Remove unnecessary browser chrome or desktop elements
5. **Annotate if helpful** - Add arrows or callouts to highlight key features
6. **Keep file sizes reasonable** - Optimize images to keep the repository size manageable

## Current Status

- [ ] demo.gif - Not yet created
- [ ] screenshot-results.png - Not yet created
- [ ] screenshot-editor.png - Optional, not yet created

Once created, these files should be placed in this directory and will automatically be referenced by the main README.md.
