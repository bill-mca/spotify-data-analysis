// Spotify Data Analyzer - Client-Side Application
// Main application logic

class SpotifyDataAnalyzer {
    constructor() {
        this.data = {
            basic: {},
            extended: {},
            playlists: null,
            library: null
        };
        
        this.initializeEventListeners();
    }

    initializeEventListeners() {
        const fileInput = document.getElementById('fileInput');
        const exploreBtn = document.getElementById('exploreBtn');
        const patternsBtn = document.getElementById('patternsBtn');
        const podcastBtn = document.getElementById('podcastBtn');
        const audiobookBtn = document.getElementById('audiobookBtn');
        const rankingsBtn = document.getElementById('rankingsBtn');
        const playlistBtn = document.getElementById('playlistBtn');
        const exportBtn = document.getElementById('exportBtn');

        fileInput.addEventListener('change', (e) => this.handleFileUpload(e));
        exploreBtn.addEventListener('click', () => this.runAnalysis('explore'));
        patternsBtn.addEventListener('click', () => this.runAnalysis('patterns'));
        podcastBtn.addEventListener('click', () => this.runAnalysis('podcast'));
        audiobookBtn.addEventListener('click', () => this.runAnalysis('audiobook'));
        rankingsBtn.addEventListener('click', () => this.runAnalysis('rankings'));
        playlistBtn.addEventListener('click', () => this.runAnalysis('playlists'));
        exportBtn.addEventListener('click', () => this.exportResults());
    }

    async handleFileUpload(event) {
        const files = Array.from(event.target.files);
        const fileListDiv = document.getElementById('fileList');
        
        if (files.length === 0) {
            fileListDiv.innerHTML = '<p>No files selected</p>';
            return;
        }

        // Display selected files
        fileListDiv.innerHTML = '';
        files.forEach(file => {
            const fileItem = document.createElement('div');
            fileItem.className = 'file-item';
            fileItem.textContent = `${file.name} (${(file.size / 1024 / 1024).toFixed(2)} MB)`;
            fileListDiv.appendChild(fileItem);
        });

        // Process files
        for (const file of files) {
            await this.processFile(file);
        }

        // Show analysis section
        document.getElementById('analysisSection').style.display = 'block';
    }

    async processFile(file) {
        return new Promise((resolve, reject) => {
            const reader = new FileReader();
            
            reader.onload = async (e) => {
                try {
                    const content = e.target.result;
                    const jsonData = JSON.parse(content);
                    
                    // Determine file type based on name and structure
                    if (file.name.includes('StreamingHistory_music')) {
                        this.data.basic.music = jsonData;
                    } else if (file.name.includes('StreamingHistory_podcast')) {
                        this.data.basic.podcast = jsonData;
                    } else if (file.name.includes('StreamingHistory_audiobook')) {
                        this.data.basic.audiobook = jsonData;
                    } else if (file.name.includes('Streaming_History_Audio')) {
                        // Extended history files
                        if (!this.data.extended.audio) this.data.extended.audio = [];
                        this.data.extended.audio = this.data.extended.audio.concat(jsonData);
                    } else if (file.name.includes('Playlist')) {
                        this.data.playlists = jsonData;
                    } else if (file.name.includes('YourLibrary')) {
                        this.data.library = jsonData;
                    }
                    
                    resolve();
                } catch (error) {
                    console.error('Error parsing JSON file:', file.name, error);
                    reject(error);
                }
            };
            
            reader.onerror = () => reject(new Error('Error reading file'));
            reader.readAsText(file);
        });
    }

    async runAnalysis(type) {
        // Show loading indicator
        document.getElementById('loadingIndicator').style.display = 'block';
        document.getElementById('resultsContainer').style.display = 'none';
        
        try {
            let results;
            
            switch (type) {
                case 'explore':
                    results = await this.exploreData();
                    break;
                case 'patterns':
                    results = await this.analyzeListeningPatterns();
                    break;
                case 'podcast':
                    results = await this.analyzePodcasts();
                    break;
                case 'audiobook':
                    results = await this.analyzeAudiobooks();
                    break;
                case 'rankings':
                    results = await this.generateAllTimeRankings();
                    break;
                case 'playlists':
                    results = await this.exportPlaylists();
                    break;
                default:
                    throw new Error('Invalid analysis type');
            }
            
            this.displayResults(results, type);
        } catch (error) {
            console.error('Analysis error:', error);
            this.displayResults({ error: error.message }, type);
        } finally {
            // Hide loading indicator
            document.getElementById('loadingIndicator').style.display = 'none';
            document.getElementById('resultsContainer').style.display = 'block';
        }
    }

    displayResults(results, type) {
        // Store results for export
        this.currentResults = results;
        
        const titleElement = document.getElementById('resultsTitle');
        const contentElement = document.getElementById('resultsContent');
        
        // Set title based on analysis type
        const titles = {
            'explore': 'Data Exploration Results',
            'patterns': 'Listening Patterns Analysis',
            'podcast': 'Podcast Analysis',
            'audiobook': 'Audiobook Analysis',
            'rankings': 'All-Time Rankings',
            'playlists': 'Playlist Export'
        };
        
        titleElement.textContent = titles[type] || 'Analysis Results';
        
        // Format and display results
        if (results.error) {
            contentElement.innerHTML = `<p style="color: red;">Error: ${results.error}</p>`;
        } else {
            contentElement.innerHTML = this.formatResults(results);
        }
    }

    formatResults(results) {
        // Format results based on type
        if (Array.isArray(results)) {
            // If results is an array of objects, create a table
            if (results.length > 0 && typeof results[0] === 'object') {
                const headers = Object.keys(results[0]);
                let table = '<table><thead><tr>';
                
                headers.forEach(header => {
                    table += `<th>${this.formatHeader(header)}</th>`;
                });
                
                table += '</tr></thead><tbody>';
                
                results.forEach(row => {
                    table += '<tr>';
                    headers.forEach(header => {
                        let value = row[header] || '';
                        // Format numbers to be more readable
                        if (typeof value === 'number') {
                            if (header.includes('hour') || header.includes('Hour')) {
                                value = parseFloat(value).toFixed(2);
                            } else if (!Number.isInteger(value)) {
                                value = value.toLocaleString(undefined, { maximumFractionDigits: 2 });
                            }
                        }
                        table += `<td>${value}</td>`;
                    });
                    table += '</tr>';
                });
                
                table += '</tbody></table>';
                return table;
            } else {
                // Simple array, display as list
                return '<ul>' + results.map(item => `<li>${item}</li>`).join('') + '</ul>';
            }
        } else if (typeof results === 'object') {
            // Object results, display in a more structured way
            let html = '<div class="results-data">';
            
            for (const [key, value] of Object.entries(results)) {
                if (key === 'message') {
                    // Special handling for message property
                    html += `<p>${value}</p>`;
                } else if (Array.isArray(value)) {
                    if (value.length === 0) continue;
                    
                    html += `<h4>${this.formatHeader(key)}</h4>`;
                    
                    // If array contains objects, create a table
                    if (typeof value[0] === 'object') {
                        const headers = Object.keys(value[0]);
                        let table = '<table><thead><tr>';
                        
                        headers.forEach(header => {
                            table += `<th>${this.formatHeader(header)}</th>`;
                        });
                        
                        table += '</tr></thead><tbody>';
                        
                        value.forEach(row => {
                            table += '<tr>';
                            headers.forEach(header => {
                                let cellValue = row[header] || '';
                                // Format numbers to be more readable
                                if (typeof cellValue === 'number') {
                                    if (header.includes('hour') || header.includes('Hour')) {
                                        cellValue = parseFloat(cellValue).toFixed(2);
                                    } else if (!Number.isInteger(cellValue)) {
                                        cellValue = cellValue.toLocaleString(undefined, { maximumFractionDigits: 2 });
                                    }
                                }
                                table += `<td>${cellValue}</td>`;
                            });
                            table += '</tr>';
                        });
                        
                        table += '</tbody></table>';
                        html += table;
                    } else {
                        // Simple array
                        html += '<ul>' + value.map(item => `<li>${item}</li>`).join('') + '</ul>';
                    }
                } else if (typeof value === 'object') {
                    html += `<h4>${this.formatHeader(key)}</h4>`;
                    html += '<div style="margin-left: 20px;">';
                    
                    // Format nested object
                    for (const [subKey, subValue] of Object.entries(value)) {
                        let displayValue = subValue;
                        // Format numbers to be more readable
                        if (typeof subValue === 'number') {
                            if (subKey.includes('hour') || subKey.includes('Hour')) {
                                displayValue = parseFloat(subValue).toFixed(2);
                            } else if (!Number.isInteger(subValue)) {
                                displayValue = subValue.toLocaleString(undefined, { maximumFractionDigits: 2 });
                            } else {
                                displayValue = subValue.toLocaleString();
                            }
                        }
                        html += `<p><strong>${this.formatHeader(subKey)}:</strong> ${displayValue}</p>`;
                    }
                    html += '</div>';
                } else {
                    // Simple value
                    let displayValue = value;
                    // Format numbers to be more readable
                    if (typeof value === 'number') {
                        if (key.includes('hour') || key.includes('Hour')) {
                            displayValue = parseFloat(value).toFixed(2);
                        } else if (!Number.isInteger(value)) {
                            displayValue = value.toLocaleString(undefined, { maximumFractionDigits: 2 });
                        } else {
                            displayValue = value.toLocaleString();
                        }
                    }
                    html += `<p><strong>${this.formatHeader(key)}:</strong> ${displayValue}</p>`;
                }
            }
            html += '</div>';
            return html;
        } else {
            // Simple string result
            return `<p>${results}</p>`;
        }
    }

    formatHeader(header) {
        // Convert camelCase or underscore to readable format
        return header
            .replace(/([A-Z])/g, ' $1')  // Add space before capital letters
            .replace(/^./, str => str.toUpperCase())  // Capitalize first letter
            .replace(/_/g, ' ')  // Replace underscores with spaces
            .trim();
    }

    async exploreData() {
        // Combine data from all sources
        const summary = {
            basic: {},
            extended: {},
            playlists: 0,
            library: {}
        };

        // Basic streaming history
        if (this.data.basic.music) {
            summary.basic.music = {
                entries: this.data.basic.music.length,
                totalHours: this.calculateTotalHours(this.data.basic.music, 'msPlayed')
            };
        }

        if (this.data.basic.podcast) {
            summary.basic.podcast = {
                entries: this.data.basic.podcast.length,
                totalHours: this.calculateTotalHours(this.data.basic.podcast, 'msPlayed')
            };
        }

        if (this.data.basic.audiobook) {
            summary.basic.audiobook = {
                entries: this.data.basic.audiobook.length,
                totalHours: this.calculateTotalHours(this.data.basic.audiobook, 'msPlayed')
            };
        }

        // Extended streaming history
        if (this.data.extended.audio && this.data.extended.audio.length > 0) {
            summary.extended.audio = {
                entries: this.data.extended.audio.length,
                totalHours: this.calculateTotalHours(this.data.extended.audio, 'ms_played')
            };
        }

        // Playlists
        if (this.data.playlists && this.data.playlists.playlists) {
            summary.playlists = this.data.playlists.playlists.length;
        }

        // Library
        if (this.data.library) {
            summary.library = {
                tracks: this.data.library.tracks ? this.data.library.tracks.length : 0,
                albums: this.data.library.albums ? this.data.library.albums.length : 0,
                shows: this.data.library.shows ? this.data.library.shows.length : 0,
                episodes: this.data.library.episodes ? this.data.library.episodes.length : 0
            };
        }

        return summary;
    }

    calculateTotalHours(data, msField) {
        if (!data || data.length === 0) return 0;
        const totalMs = data.reduce((sum, entry) => sum + (entry[msField] || 0), 0);
        return totalMs / (1000 * 60 * 60);
    }

    async analyzeListeningPatterns() {
        // Only possible with extended data
        if (!this.data.extended.audio || this.data.extended.audio.length === 0) {
            return { message: "Extended streaming history required for listening patterns analysis" };
        }

        // Analyze by year
        const yearlyData = this.analyzeByYear(this.data.extended.audio);
        
        // Analyze by day of week
        const dayOfWeekData = this.analyzeByDayOfWeek(this.data.extended.audio);
        
        // Analyze by hour
        const hourlyData = this.analyzeByHour(this.data.extended.audio);
        
        // Skip behavior
        const skipData = this.analyzeSkipBehavior(this.data.extended.audio);

        return {
            yearly: yearlyData,
            dayOfWeek: dayOfWeekData,
            hourly: hourlyData,
            skipBehavior: skipData
        };
    }

    analyzeByYear(data) {
        const yearlyData = {};

        data.forEach(entry => {
            if (!entry.ts) return;
            
            const date = new Date(entry.ts);
            const year = date.getFullYear();
            
            if (!yearlyData[year]) {
                yearlyData[year] = { plays: 0, ms_played: 0 };
            }
            
            yearlyData[year].plays += 1;
            yearlyData[year].ms_played += entry.ms_played || 0;
        });

        // Convert ms_played to hours
        Object.keys(yearlyData).forEach(year => {
            yearlyData[year].hours = (yearlyData[year].ms_played / (1000 * 60 * 60));
        });

        return yearlyData;
    }

    analyzeByDayOfWeek(data) {
        const dayData = Array(7).fill(0).map(() => ({ plays: 0, ms_played: 0 }));
        const dayNames = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

        data.forEach(entry => {
            if (!entry.ts) return;
            
            const date = new Date(entry.ts);
            const dayIndex = date.getDay(); // 0 = Sunday, 1 = Monday, etc.
            
            dayData[dayIndex].plays += 1;
            dayData[dayIndex].ms_played += entry.ms_played || 0;
        });

        // Convert to readable format
        const result = {};
        dayData.forEach((data, index) => {
            const dayName = dayNames[index];
            result[dayName] = {
                plays: data.plays,
                hours: (data.ms_played / (1000 * 60 * 60))
            };
        });

        return result;
    }

    analyzeByHour(data) {
        const hourData = Array(24).fill(0);

        data.forEach(entry => {
            if (!entry.ts) return;
            
            const date = new Date(entry.ts);
            const hour = date.getHours();
            
            hourData[hour] += 1;
        });

        // Convert to readable format
        const result = {};
        hourData.forEach((count, hour) => {
            result[`${hour}:00`] = count;
        });

        return result;
    }

    analyzeSkipBehavior(data) {
        const artistStats = new Map();

        data.forEach(entry => {
            const artist = entry.master_metadata_album_artist_name;
            if (!artist) return;

            if (!artistStats.has(artist)) {
                artistStats.set(artist, { total: 0, skipped: 0, total_ms: 0 });
            }

            const stats = artistStats.get(artist);
            stats.total += 1;
            stats.total_ms += entry.ms_played || 0;
            if (entry.skipped) {
                stats.skipped += 1;
            }
        });

        // Convert to array and sort
        const statsArray = Array.from(artistStats.entries())
            .map(([artist, stats]) => ({
                artist,
                ...stats,
                skipRate: stats.total > 0 ? (stats.skipped / stats.total * 100) : 0,
                hours: (stats.total_ms / (1000 * 60 * 60))
            }))
            .sort((a, b) => b.total - a.total);

        // Return top artists with lowest skip rates (min 1 play for demo)
        const qualified = statsArray.filter(artist => artist.total >= 1);
        const neverSkip = qualified.filter(artist => artist.skipRate == 0)
            .sort((a, b) => b.total - a.total)
            .slice(0, 10);

        const mostSkipped = qualified
            .sort((a, b) => b.skipRate - a.skipRate)
            .slice(0, 10);

        return {
            neverSkip,
            mostSkipped
        };
    }

    async analyzePodcasts() {
        if (!this.data.basic.podcast || this.data.basic.podcast.length === 0) {
            return { message: "No podcast data available" };
        }

        const data = this.data.basic.podcast;
        
        // Overview
        const totalEntries = data.length;
        const totalHours = this.calculateTotalHours(data, 'msPlayed');
        
        // Unique shows
        const shows = new Set(data.map(entry => entry.podcastName).filter(name => name));
        
        // Top podcasts by listening time
        const podcastStats = new Map();
        data.forEach(entry => {
            const podcast = entry.podcastName;
            if (!podcast) return;
            
            if (!podcastStats.has(podcast)) {
                podcastStats.set(podcast, { episodes: 0, ms_played: 0 });
            }
            
            const stats = podcastStats.get(podcast);
            stats.episodes += 1;
            stats.ms_played += entry.msPlayed || 0;
        });

        // Convert to array and sort by time
        const sortedPodcasts = Array.from(podcastStats.entries())
            .map(([podcast, stats]) => ({
                podcast,
                episodes: stats.episodes,
                hours: (stats.ms_played / (1000 * 60 * 60))
            }))
            .sort((a, b) => b.hours - a.hours)
            .slice(0, 20);

        return {
            totalEpisodes: totalEntries,
            totalHours,
            uniquePodcasts: shows.size,
            topPodcasts: sortedPodcasts
        };
    }

    async analyzeAudiobooks() {
        if (!this.data.basic.audiobook || this.data.basic.audiobook.length === 0) {
            return { message: "No audiobook data available" };
        }

        const data = this.data.basic.audiobook;
        
        // Overview
        const totalEntries = data.length;
        const totalHours = this.calculateTotalHours(data, 'msPlayed');
        
        // Unique books and authors
        const books = new Set(data.map(entry => entry.audiobookName).filter(name => name));
        const authors = new Set(data.map(entry => entry.authorName).filter(name => name));
        
        // Top audiobooks by listening time
        const audiobookStats = new Map();
        data.forEach(entry => {
            const book = entry.audiobookName;
            const author = entry.authorName;
            if (!book) return;
            
            if (!audiobookStats.has(book)) {
                audiobookStats.set(book, { 
                    chapters: 0, 
                    ms_played: 0, 
                    author: author || 'Unknown' 
                });
            }
            
            const stats = audiobookStats.get(book);
            stats.chapters += 1;
            stats.ms_played += entry.msPlayed || 0;
        });

        // Convert to array and sort by time
        const sortedAudiobooks = Array.from(audiobookStats.entries())
            .map(([book, stats]) => ({
                audiobook: book,
                author: stats.author,
                chapters: stats.chapters,
                hours: (stats.ms_played / (1000 * 60 * 60))
            }))
            .sort((a, b) => b.hours - a.hours)
            .slice(0, 20);

        return {
            totalChapters: totalEntries,
            totalHours,
            uniqueAudiobooks: books.size,
            uniqueAuthors: authors.size,
            topAudiobooks: sortedAudiobooks
        };
    }

    async generateAllTimeRankings() {
        if (!this.data.extended.audio || this.data.extended.audio.length === 0) {
            return { message: "Extended streaming history required for all-time rankings" };
        }

        const data = this.data.extended.audio;
        
        // Top artists by plays and time
        const artistStats = new Map();
        data.forEach(entry => {
            const artist = entry.master_metadata_album_artist_name;
            const track = entry.master_metadata_track_name;
            const album = entry.master_metadata_album_album_name;

            if (!artist) return;

            if (!artistStats.has(artist)) {
                artistStats.set(artist, { plays: 0, ms_played: 0, tracks: new Set(), albums: new Set() });
            }

            const stats = artistStats.get(artist);
            stats.plays += 1;
            stats.ms_played += entry.ms_played || 0;

            if (track) stats.tracks.add(track);
            if (album) stats.albums.add(album);
        });

        // Convert to array and sort
        const sortedArtists = Array.from(artistStats.entries())
            .map(([artist, stats]) => ({
                artist,
                plays: stats.plays,
                hours: (stats.ms_played / (1000 * 60 * 60)),
                uniqueTracks: stats.tracks.size,
                uniqueAlbums: stats.albums.size
            }))
            .sort((a, b) => b.plays - a.plays);

        // Top tracks
        const trackStats = new Map();
        data.forEach(entry => {
            const artist = entry.master_metadata_album_artist_name;
            const track = entry.master_metadata_track_name;

            if (!artist || !track) return;

            const key = `${artist} - ${track}`;
            if (!trackStats.has(key)) {
                trackStats.set(key, { plays: 0, ms_played: 0 });
            }

            const stats = trackStats.get(key);
            stats.plays += 1;
            stats.ms_played += entry.ms_played || 0;
        });

        const sortedTracks = Array.from(trackStats.entries())
            .map(([track, stats]) => ({
                track,
                plays: stats.plays,
                hours: (stats.ms_played / (1000 * 60 * 60))
            }))
            .sort((a, b) => b.plays - a.plays)
            .slice(0, 100);

        // Top albums
        const albumStats = new Map();
        data.forEach(entry => {
            const artist = entry.master_metadata_album_artist_name;
            const album = entry.master_metadata_album_album_name;
            const track = entry.master_metadata_track_name;

            if (!artist || !album) return;

            const key = `${artist} - ${album}`;
            if (!albumStats.has(key)) {
                albumStats.set(key, { plays: 0, ms_played: 0, tracks: new Set() });
            }

            const stats = albumStats.get(key);
            stats.plays += 1;
            stats.ms_played += entry.ms_played || 0;
            if (track) stats.tracks.add(track);
        });

        const sortedAlbums = Array.from(albumStats.entries())
            .map(([album, stats]) => ({
                album,
                plays: stats.plays,
                hours: (stats.ms_played / (1000 * 60 * 60)),
                uniqueTracks: stats.tracks.size
            }))
            .sort((a, b) => b.plays - a.plays)
            .slice(0, 50);

        return {
            topArtists: sortedArtists.slice(0, 50),
            topTracks: sortedTracks,
            topAlbums: sortedAlbums
        };
    }

    async exportPlaylists() {
        if (!this.data.playlists || !this.data.playlists.playlists) {
            return { message: "No playlist data available" };
        }

        const playlists = this.data.playlists.playlists;
        const playlistInfo = playlists.map(playlist => ({
            name: playlist.name || 'Unknown',
            lastModified: playlist.lastModifiedDate || 'Unknown',
            itemCount: playlist.items ? playlist.items.length : 0
        }));

        return {
            totalPlaylists: playlists.length,
            totalTracks: playlists.reduce((sum, pl) => sum + (pl.items ? pl.items.length : 0), 0),
            playlists: playlistInfo
        };
    }

    exportResults() {
        const resultsContent = document.getElementById('resultsContent');
        if (!resultsContent) return;

        // Get the current results to convert to CSV
        const currentResults = this.getCurrentResults();
        if (!currentResults) {
            alert('No results to export');
            return;
        }

        // Convert results to CSV
        const csvContent = this.convertToCSV(currentResults);
        
        // Create download link
        const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.setAttribute('href', url);
        link.setAttribute('download', 'spotify_analysis_results.csv');
        link.style.visibility = 'hidden';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    }

    getCurrentResults() {
        return this.currentResults || null;
    }

    convertToCSV(results) {
        if (!results) return '';
        
        // Handle different result types
        if (Array.isArray(results)) {
            if (results.length === 0) return '';
            
            // If it's an array of objects, create CSV with headers
            if (typeof results[0] === 'object') {
                const headers = Object.keys(results[0]);
                const csvRows = [headers.join(',')];
                
                results.forEach(row => {
                    const values = headers.map(header => {
                        let value = row[header] || '';
                        // Escape commas and quotes in values
                        if (typeof value === 'string' && (value.includes(',') || value.includes('"'))) {
                            value = `"${value.replace(/"/g, '""')}"`;
                        }
                        return value;
                    });
                    csvRows.push(values.join(','));
                });
                
                return csvRows.join('\n');
            } else {
                // Simple array, put each item on a new line
                return results.join('\n');
            }
        } else if (typeof results === 'object') {
            // For objects, we'll create a simple key-value CSV
            const csvRows = ['Key,Value'];
            for (const [key, value] of Object.entries(results)) {
                let valueStr = '';
                if (Array.isArray(value)) {
                    valueStr = value.join('; ');
                } else if (typeof value === 'object') {
                    valueStr = JSON.stringify(value);
                } else {
                    valueStr = String(value);
                }
                
                // Escape commas and quotes in values
                if (valueStr.includes(',') || valueStr.includes('"')) {
                    valueStr = `"${valueStr.replace(/"/g, '""')}"`;
                }
                
                csvRows.push(`${key},${valueStr}`);
            }
            return csvRows.join('\n');
        } else {
            // Simple string
            return results.toString();
        }
    }
}

// Initialize the application when the page loads
document.addEventListener('DOMContentLoaded', () => {
    new SpotifyDataAnalyzer();
});