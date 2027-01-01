# Khmer Video Studio

Make and edit Khmer videos by telling an AI agent what you want.

## Start

1. Open this folder in Claude Code or Antigravity. It pulls the team's newest files from GitHub first.
2. Tell the AI what you want, in Khmer or English:
   - **Story video:** write a story idea (or just *"make me a video"*). The AI runs the whole flow and gives you **one finished video** in `output/`.
   - **Other video** (cutting a real clip, a guide, a poster): the AI walks through brief → script → voice → draft → final and waits for your OK at each step.

## Story video flow: one message, one finished file

Write your story idea, or only **"make me a video"**. You get one finished video in `output/` with voices and music. New teammates: read [docs/TEAM-GUIDE.md](docs/TEAM-GUIDE.md).

```text
Your idea  ──▶  Check map (story.py places)  ──▶  Write story.json
                                                      │
                     (if a new place is needed)       ▼
                     Add to map (no Blender)  ◀──  check & look (inspect stills)
                     & check day/night still          │
                                                      ▼
                                               make (voices + music + render + QA)
                                                      │
                                                      ▼
                                           output/YYYY-MM-DD-name.mp4
```

The 3D village and town (**148 built-in places** including the country road, mountains, Love Bridge, New Year square, palace, flower garden, the big night market, and Ah Leap's `loklak_shop`; **31 people** with voices, homes and jobs; **430 reusable parts** and **35 ready sets**) live in `projects/_story-kit/` and `projects/_village-map/`. Any new shop, stall, home or place added via `"new_places"` stays permanently in `projects/_story-kit/added-places.json` for future videos and the walk page (`python3 tools/walk.py`) — no Blender needed. The world looks real (light, grass, leaves, wood, water) and the people are 2D drawings. Normal laptops work too (`--light` or `WAITING` queue).

Paste popular posts into [docs/STORIES.md](docs/STORIES.md). The AI cannot reliably see what is viral on Facebook by itself.

## Workflow for other videos

| Step | The AI makes | You check | Saved in the video's folder |
|---|---|---|---|
| 1. Brief | A short plan | Is this the right idea? | `brief.md` |
| 2. Script | Khmer text, one sentence per line | Wording and facts | `script.txt` |
| 3. Voice | Narration and timing | How it sounds | `voice/` |
| 4. Draft | A quick video | Pictures, text, speed | `drafts/` |
| 5. Final | Full-quality video | Last look | `output/` in the main folder |
| 6. Save | Uploads the work to GitHub when you ask | | GitHub |

Give feedback with times: *"At 0:12, make the text bigger."*

## Narrators

| Name | Sound |
|---|---|
| `scary` | Old, deep, slow and mysterious |
| `funny-a` | Playful, lower male voice |
| `funny-b` | Playful, higher and faster |

## Folders

| Folder | What goes in it |
|---|---|
| `input/` | Your clips, photos and music. The AI never changes them. |
| `references/` | Videos whose style you like, with a `style.md` for each |
| `projects/` | One folder per video. Stories are started by `tools/story.py new`. Copy `_template` for other videos. |
| `voices/` | Saved narrators |
| `output/` | Finished videos |
| `remotion/`, `tools/` | Code and AI models |
| `docs/` | Guides |

**Not on GitHub:** videos, downloaded references, music and AI models. Share those with Google Drive or a similar service.

## More help

- [docs/TEAM-GUIDE.md](docs/TEAM-GUIDE.md): how a teammate makes a video with one message
- [projects/_story-kit/README.md](projects/_story-kit/README.md): how a story file is written
- [docs/GUIDE.md](docs/GUIDE.md): giving references, the AI workflow, and how editing works
- [docs/STORIES.md](docs/STORIES.md): trend links, ideas, and stories already made
- [docs/SETUP.md](docs/SETUP.md): installing the tools, and commands
- [docs/MODELS.md](docs/MODELS.md): why these Khmer models were chosen
- [PROGRESS.md](PROGRESS.md): what is done and what is next
- [AGENTS.md](AGENTS.md): rules for AI agents

## Changing to another AI agent

Stop the first agent, open this folder in the other one, and paste:

```text
Read AGENTS.md and PROGRESS.md. Pull from GitHub first.
Tell me what is done and what is next. Then wait for my OK.
```
