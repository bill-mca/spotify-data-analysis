# Spotify Data Analyzer - Client-Side Web Application

A privacy-focused web application that allows users to analyze their Spotify listening data completely in their browser without sending any data to external servers.

## Features

- **Data Exploration**: Get an overview of your Spotify listening history
- **Listening Patterns**: Analyze your music listening habits over time
- **Podcast Analysis**: Understand your podcast consumption
- **Audiobook Analysis**: Track your audiobook listening
- **All-Time Rankings**: Generate top artists, albums, and tracks
- **Playlist Export**: Export your playlists to various formats
- **CSV Export**: Download analysis results as CSV files

## How It Works

1. **Privacy First**: All processing happens in your browser - no data is sent to any server
2. **File Upload**: Upload your Spotify data export files directly to the browser
3. **Analysis**: JavaScript processes the data and generates insights
4. **Export**: Download results as CSV files if needed

## Getting Your Spotify Data

### Option 1: Basic Data (Quick - 5 days)
1. Go to your [Spotify Account Privacy Settings](https://www.spotify.com/account/privacy/)
2. Scroll to "Download your data"
3. Request "Account data"
4. Wait 5-30 days for email with download link
5. Download and extract the ZIP file

### Option 2: Extended Streaming History (Detailed - 30 days)
1. Go to your [Spotify Account Privacy Settings](https://www.spotify.com/account/privacy/)
2. Scroll to "Download your data"
3. Request "Extended streaming history"
4. Wait up to 30 days for email with download link
5. Download and extract the ZIP file

## Using the Application

1. Open `index.html` in your web browser
2. Click "Choose Files" to upload your Spotify data export files
3. Select the appropriate JSON files from your export:
   - `StreamingHistory_music_0.json` - Music listening history
   - `StreamingHistory_podcast_0.json` - Podcast listening history
   - `StreamingHistory_audiobook_0.json` - Audiobook listening history
   - `Streaming_History_Audio_*.json` - Extended audio history (multiple files possible)
   - `Playlist1.json` - Your playlists
   - `YourLibrary.json` - Saved tracks, albums, etc.
4. Click one of the analysis buttons:
   - **Explore Data**: Get an overview of your data
   - **Listening Patterns**: Analyze when and how you listen
   - **Podcast Analysis**: Analyze podcast habits
   - **Audiobook Analysis**: Analyze audiobook habits
   - **All-Time Rankings**: Generate top artists/tracks/albums
   - **Export Playlists**: Get playlist information
5. View results in the browser
6. Click "Export Results as CSV" to download results as a CSV file

## File Structure

```
spotify-data-analyzer/
├── index.html          # Main application page
├── app.js              # Main JavaScript application logic
├── test.html           # Test page with sample data
└── README.md           # This documentation
```

## Technical Details

### Data Processing
- Uses HTML5 File API to read local JSON files
- Processes data using pure JavaScript (no external dependencies)
- Supports both basic and extended Spotify data formats

### Supported Data Types
- Basic streaming history (music, podcasts, audiobooks)
- Extended streaming history with detailed metadata
- Playlist information
- Library data (saved tracks, albums, shows)

### Analysis Capabilities
- Temporal analysis (by year, month, day, hour)
- Artist, album, and track rankings
- Skip behavior analysis
- Platform usage patterns
- Podcast and audiobook consumption patterns

## Privacy & Security

- **No Data Transmission**: All processing happens in your browser
- **No External Dependencies**: Application works offline
- **No Tracking**: No analytics, cookies, or tracking of any kind
- **Secure**: Uses modern web standards for file handling

## Browser Compatibility

The application works with all modern browsers that support:
- HTML5 File API
- JavaScript ES6+ features
- Blob API for file downloads

Tested on:
- Chrome 60+
- Firefox 50+
- Safari 11+
- Edge 16+

## Limitations

- Large data files may take longer to process
- Browser memory limitations may affect very large datasets
- Requires user to manually upload data files

## Development

The application was converted from the original Python scripts to JavaScript while maintaining the same analysis capabilities. The conversion preserved all the original functionality while adapting to browser-based execution.

## Support

If you encounter issues:
1. Ensure your Spotify data files are in the correct JSON format
2. Check browser console for any error messages
3. Verify that you're using a modern browser with JavaScript enabled

## License

MIT License - feel free to use and modify for your own purposes.