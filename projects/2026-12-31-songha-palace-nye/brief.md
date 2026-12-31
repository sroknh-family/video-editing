# Alone in Front of the Palace «ផឹកម្នាក់ឯងមុខវាំង» (New Year 2027 — Sroknh & Sroknh Edu)

- **Make:** A funny and heartfelt New Year's Eve (31 Dec 2026 → 1 Jan 2027) short film in a high-shader 3D Phnom Penh Royal Palace Riverfront Park + 3D mid-December flashback locations (Songha's coding desk on 12 Dec & café date on 14 Dec) with flat 2D cartoon stick characters. Ah Songha was so busy back in mid-December updating `sroknh.com` for high-school students and building `edu.sroknh.com` (Sroknh Edu) for teachers to manage tuition classes that his girlfriend Lina got upset and stopped talking to him on 14 December. Now alone and sad on New Year's Eve, he goes outside to drink alone and watch the midnight fireworks in front of the Royal Palace — facing hilarious solo-drinking torture from a blunt riverside vendor, a cheerful couple asking him to photograph them, and his chaotic friend Pu Hour, before an unexpected thank-you from a real teacher and high-school student and a midnight fireworks surprise from Lina.
- **For:** TikTok and Facebook, 1080x1920, 30 fps
- **Watched by:** Young Cambodians, high-school students, tuition teachers, and Sroknh followers
- **Length:** v3 232.9 seconds, v2 194.9 seconds, v1 183.5 seconds
- **Status:** Final v1 rendered and QA-verified on 31 December 2026 (`output/2026-12-31-songha-palace-nye-v1.mp4`, 1080×1920, 30 fps, 10.2 Mbps, -15.0 LUFS, -1.5 dBTP; plus `-v1-no-music.mp4` at -16.2 LUFS). HyperFrames check passed (0 errors), FFprobe/loudness/black/freeze/silence checks passed (0 issues), Krama v3 scored 30/30 lines (29/30 ≤ 0.07 error, 19 exact `0.00`), and stills verified across all scenes. Waiting for user to watch, listen, and confirm Khmer wording.
- **v2, 31 December 2026:** adds the song «គាំង» (Nick IT ft. Chan Sreykhouch) to the sad scenes, a 12-second listening scene and song credits. Files: `output/2026-12-31-songha-palace-nye-v2.mp4` and `-v2-no-music.mp4`. Waiting for the user to watch and listen. To rebuild, put the song at `assets/song/kang-nick-it.mp3` (not in Git; source: TikTok 7717669692457979142, a 52-second clip), run `build_audio.py`, then render.
- **v3, 31 December 2026 (done, waiting for the user to watch and listen):** the user sent the TikTok sound of «បួងសួង» (Pray) by Nick IT and asked for a sad scene built on what the song says, with crying as the main thing. The listening scene now lasts 50 seconds with no talking, 1:48 to 2:37. Each mark in `build_audio.py` (`photos`, `cry`, `pray`, `memory`, `gone`, `walk`, `fall`, `far`) follows a part of the song: he looks at old photos and she fades out of the last one, breaks down, prays by the river, sees her and loses her when he reaches out, walks alone past the couples, falls and sobs. «បួងសួង» plays on New Year's Eve; «គាំង» now plays only in the 14 December café. The words of the song are not written on screen. To rebuild, also put the sound at `assets/song/buong-suong-nick-it.mp3` (not in Git; source: TikTok 7720607040053234964, 49 seconds).
- **v1 files:** `output/2026-12-31-songha-palace-nye-v1.mp4` and `output/2026-12-31-songha-palace-nye-v1-no-music.mp4`.

## Script translation (30 lines)

1. `songha` — Happy New Year... to this empty chair!
2. `nar` — Night of December 31 in front of the Royal Palace! Everyone came out in couples... so why is Ah Songha sitting here drinking alone like this?
3. `nar` — This didn't just happen near New Year's! It blew up way back in mid-December!
4. `songha` — Almost done! Updating Sroknh so high-school students can use it easily, and building Sroknh Edu so tuition teachers can manage students and tuition fees!
5. `lina` — Babe! On December 14 let's go eat together okay? We haven't gone out in so long!
6. `songha` — Yes babe! Got it... wait five minutes, I'm fixing a bit of code!
7. `songha` — Sorry babe! A teacher asked to add a tuition payment tracker feature!
8. `lina` — Do you love your computer more than me? Always "five minutes" over and over!
9. `lina` — Stay with Sroknh then! Don't call me anymore!
10. `nar` — Ever since December 14, Songha's been left behind... so on New Year's Eve, he came out to drink alone and watch fireworks in front of the Palace!
11. `uncle` — Hey bro! Seating for two or just alone?
12. `songha` — Just alone, Uncle! I love my freedom!
13. `uncle` — Okay! Then I'll take the empty chair away and throw in a box of tissues for free! The New Year Heartbreak Combo!
14. `songha` — Uncle... are you selling drinks or emotional damage?
15. `dara` — Oh! Bro Songha! Help take a couple photo for us in front of the Royal Palace!
16. `songha` — Smile... one, two, three... the photographer's heart is shattered.
17. `hour` — Ah Songha! Heard you came to drink alone heartbroken? Don't worry, Pu Hour is here to keep you company!
18. `songha` — I wanted quiet alone time... and now you're calling yourself Pu Hour too?!
19. `hour` — Hey, I'm famous across the whole village! Don't be so sad, have another drink and watch the fireworks!
20. `songha` — Sometimes I wonder... working so hard on Sroknh for high-school students, and Sroknh Edu for teachers... yet in the end I upset the person closest to me.
21. `teacher` — Hey! Are you the one who made Sroknh Edu? Thank you so much! Now I manage my tuition students without chaos—that's why I finally have time to come out for New Year's Eve!
22. `student` — Yes bro! I'm a high-school student using the new Sroknh every day—it makes studying and finding info so easy!
23. `songha` — Thank you Teacher... thank you bro... at least all that exhaustion in December wasn't for nothing.
24. `mc` — Five! Four! Three! Two! One! Happy New Year 2027!
25. `lina` — I'm still mad about December... but I didn't want you drinking alone on New Year's Eve!
26. `lina` — This new year... don't make me wait five minutes again okay!
27. `songha` — I promise babe! In the new year I'll fix code even faster... just two minutes!
28. `lina` — Ah Songha!!
29. `hour` — Ohh so touching! Uncle! Bring that tissue box over to Pu Hour instead!
30. `nar` — No matter how busy you are helping students and teachers... never forget the ones beside you! Happy New Year 2027 from Sroknh and Sroknh Edu!
