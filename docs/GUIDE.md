# Guide: references, AI workflow and editing

> **Story videos** now use the one-message story kit — see [TEAM-GUIDE.md](TEAM-GUIDE.md) and [projects/_story-kit/README.md](../projects/_story-kit/README.md). Use this guide for **giving style references** and for **non-story videos** (cutting real clips, guides, posters). Where this guide says "Claude", it means whichever AI agent is working (Claude Code, Antigravity, or another).

## How to give Claude a reference

A reference shows the style you want. Put each one in its own folder inside `references/`.

### What you can give

| Reference | How to give it | What Claude can learn from it |
|---|---|---|
| **Video file** | MP4 or MOV in `references/` | Cut speed, scene order, framing, text style, colours |
| **Screenshots** | 3 to 10 images | Layout, fonts, colours, subtitle position |
| **Screen recording** | Record the part you like | Movement and transitions |
| **Link** | Paste it in the chat | Same as a video file, if you have the right to download it and yt-dlp supports the site |
| **Audio** | MP3 or WAV | Length, loudness, pauses, and possibly tempo |
| **Brand files** | Logo, colour codes, fonts | Exact brand look |
| **Old project** | Its name in `projects/` | The same style and settings again |
| **Words** | "Calm, like a documentary" | General mood, so expect more guessing |

**Best choice:** a short video file, plus one sentence about what you like in it.

### What Claude can and cannot sense

- **Images:** Claude can look at them directly.
- **Video:** Claude does not watch it like a person. It takes still pictures from the video and measures where the cuts are. Fast movement between two stills can be missed, so tell Claude about any movement that matters.
- **Sound:** Claude cannot hear it. It can measure loudness and silence, and read a transcript. It cannot judge whether a voice sounds natural or a song feels right. **You are the ears of the studio.**

### Say what to copy

Add a `notes.md` beside the reference, or write this in the chat:

```text
Copy:         fast cuts, big text in the middle, zoom on each photo
Do not copy:  the colours, the music
Best moment:  0:04 to 0:09
```

### What happens to a reference

```text
reference video
   |-- find the cuts ---------> average scene length
   |-- take still pictures ---> layout, colours, text style
   |-- measure the sound -----> pauses and loudness
   '-- your notes ------------> what matters most
            |
            v
       style.md  (a short style guide, which you check and correct)
            |
            v
       used for your new video
```

A reference guides the **style**. Claude will not reuse someone else's footage, music or logo in your video unless you have the right to use it.

## The AI workflow

```text
 YOU                         CLAUDE                          TOOLS
 ---                         ------                          -----
 1. Request + files  ----->  2. Check files and references -> FFprobe, FFmpeg
                             3. Write edit plan + script
 4. Approve plan     <-----
                     ----->  5. Make Khmer voice ----------> VoxCPM2
 6. Listen to voice  <-----
                     ----->  7. Time scenes to the voice
                             8. Edit clips ----------------> FFmpeg
                                Make animated scenes ------> HyperFrames
                             9. Make draft and check it
 10. Watch draft     <-----
     Ask for changes ----->      (go back to the step that changed)
     Approve         ----->  11. Make final video ---------> output/
```

### Who does what

| Claude does | You do |
|---|---|
| Suggests the story and writes the script | Check that the facts and Khmer wording are right |
| Chooses cuts, timing and layout | Decide whether it feels right |
| Runs the tools | Listen to the voice and music |
| Checks size, length, loudness and text position | Give final approval |

### Why the voice comes before the pictures

The length of the voice decides the length of each scene. If the pictures came first, every script change would break the timing.

### What Claude checks before showing you a draft

- The video opens, and its length and size are correct.
- Khmer letters are joined correctly and not cut off.
- Text does not cover faces or sit under TikTok's buttons.
- Voice and subtitles match in time.
- Music is quieter than the voice.
- There are no unexpected black or frozen parts.

## How editing works (architecture)

### The main idea

Claude never changes your original clip. It writes an **edit plan**, a list of instructions, and the tools follow that plan to make a new video. To change the video, Claude changes the plan and makes it again.

```text
 input/ (originals, never changed)
    |
    v
 +-----------+     +------------------+     +------------------+
 | 1. INSPECT| --> | 2. EDIT PLAN     | --> | 3. BUILD PARTS   |
 | size, fps,|     | what, when,      |     | clips     FFmpeg |
 | cuts,     |     | where, how long  |     | graphics  Hyper- |
 | silence   |     |                  |     |           Frames |
 +-----------+     +------------------+     | voice    VoxCPM2 |
                            ^               +------------------+
                            |                        |
                      your changes                   v
                            |               +------------------+
 output/ <-- 5. EXPORT <-- draft check <--- | 4. COMBINE       |
                                            | layers + sound   |
                                            +------------------+
```

### Example edit plan

This shows the idea. The exact format will be decided when the studio is built.

```json
{
  "size": "1080x1920",
  "fps": 30,
  "scenes": [
    { "type": "clip", "file": "input/shop.mp4", "from": 4.0, "to": 7.5 },
    { "type": "graphic", "text": "កាហ្វេថ្មី", "seconds": 3 }
  ],
  "voice": { "file": "voice/voice.mp3" },
  "music": { "file": "input/song.mp3", "quietUnderVoice": true },
  "subtitles": { "file": "subtitles.srt", "position": "bottom" }
}
```

### Layers

The video is a stack. A higher layer covers a lower one.

```text
 TOP     subtitles
         logo and titles
         animated graphics
 BOTTOM  your video clips and photos
 -------------------------------------
 SOUND   voice (loudest)
         original clip sound
         music (goes quiet under the voice)
```

### What each edit means

| Edit | What happens | Tool |
|---|---|---|
| Cut or trim | Keep only the chosen times | FFmpeg |
| Join | Put clips in order, after matching size and speed | FFmpeg |
| Transition | Fade one clip into the next | FFmpeg |
| Resize | Crop or fit to 9:16, 16:9 or 1:1 | FFmpeg |
| Remove silence | Find quiet parts and cut them | FFmpeg |
| Green screen | Replace one colour with a background | FFmpeg |
| Balance sound | Set loudness and lower music under the voice | FFmpeg |
| Title or animation | Build it as a web page and record each frame | HyperFrames |
| Khmer subtitles | Draw them with a Khmer font as a top layer | HyperFrames |

### Video sizes

| Where | Shape | Size |
|---|---|---|
| TikTok, Reels, Shorts | 9:16 vertical | 1080 x 1920 |
| YouTube, presentation | 16:9 wide | 1920 x 1080 |
| Square post | 1:1 | 1080 x 1080 |

## Limits and rules

- **Khmer needs a human check.** Claude can make mistakes in wording, and the voice can mispronounce words.
- **Use media you have rights to.** This includes music, clips, photos and fonts.
- **Be honest with real people.** No fake videos showing a real person doing or saying something they did not.
- **Label AI content** where TikTok, YouTube or Facebook requires it.
- **Claude will not post videos.** You upload the final file yourself.
- **Watch your storage.** Video files are large. This Mac had 171 GB free on 28 December 2026.
