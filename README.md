[DISCLAMER]
This is vibe coded project that I want to share for free.

[DISCRIPTION]
YouTube Downloader is a lightweight local desktop application built in Python that allows users to download YouTube media in high-quality formats through a simple and fast interface.

The application supports:

WAV audio export
High-quality MP3 conversion
Highest-quality MP4 downloads

The software uses:

yt-dlp for media extraction
FFmpeg for audio/video processing
Tkinter for the desktop UI

Designed for local workflows, the application focuses on simplicity, speed, and high-quality media conversion while running entirely on the user’s machine.


You can also try Instagram Videos, It did worked for me :)

[How to use it]
First you need to download the following file to make the script work as intended.

https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip?utm_source

After downloading and extracting you will get 3 files-
ffmpeg.exe
ffplay.exe
ffprobe.exe

Copy these files:

ffmpeg.exe
ffprobe.exe

into:
C:\Windows\System32

[Antivirus Warning]
Some antivirus software falsely flags FFmpeg because:
it is command-line based
heavily used in automation tools
Official builds from trusted sources are generally safe.

Now just open the terminal from where the app.py(not the FFmpeg file) is downloaded, and paste the following command,
#"py (ScriptName).py"
  I.E. "py app.py"

Paste YouTube Link
Copy a YouTube video URL and paste it into the input field.

Example:
https://www.youtube.com/watch?v=XXXXXXXX
Select Output Format
Choose one of the available formats:
WAV
MP3
MP4
Format Details
Format	Output
WAV	Uncompressed audio
MP3	Highest bitrate MP3 conversion
MP4	Highest available video quality

Start Download
Click the Download button.
The application will:
Fetch the media
Download the source stream
Convert the media using FFmpeg
Save the final output

Locate Downloaded Files
Downloaded files are automatically saved inside:

downloads/

This directory can me modified in the code,

Current Features
Simple lightweight UI
Local processing
WAV export
High-quality MP3 export
Highest-quality MP4 export
FFmpeg conversion pipeline
yt-dlp integration
Executable support via PyInstaller

Have Fun.!
