# Khmer Video Studio

Make and edit Khmer videos by telling an AI agent what you want.

## Start

1. Open this folder in Claude Code or Antigravity. It pulls the team's newest files first.
2. Say what you want, in Khmer or English. For example: *"Make a 30-second scary story for TikTok about an old well. Use the scary narrator."*
3. Check each step below before the AI continues.

## Daily video

Say **"make me a video"**. The AI looks for a trend and shows three funny ideas. You choose one, approve the Khmer script, and get a finished cartoon video with moving characters.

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
| `projects/` | One folder per video. Copy `_template` to start, `_motion-template` for moving characters, or `_village-map` for stories in the 3D village. |
| `voices/` | Saved narrators |
| `output/` | Finished videos |
| `remotion/`, `tools/` | Code and AI models |
| `docs/` | Guides |

**Not on GitHub:** videos, downloaded references, music and AI models. Share those with Google Drive or a similar service.

## More help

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
