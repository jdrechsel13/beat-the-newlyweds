# Beat the Newlyweds

*🇩🇪 Auf der Suche nach der deutschen Version? Schau dir **[Schlag das Brautpaar](https://github.com/jdrechsel13/schlag-das-brautpaar)** an.*

A free open-source DIY kit to host your own **“Beat the Newlyweds”** wedding game show: **Team Newlyweds** faces off against **Team Audience** (with fresh guest volunteers stepping up for every game) — either **PowerPoint-only** or as a full **live TV-style broadcast with OBS Studio**, scoreboards, sound effects, and background music.

*(Independent DIY fan project inspired by classic TV game shows — not affiliated with any television network or production company.)*

## Preview

| PowerPoint Only (Animated Template) | PowerPoint + OBS Studio (Live Broadcast View) |
|---|---|
| ![PowerPoint Preview](docs/media/preview-pptx.gif) | ![OBS Studio Live View](docs/media/preview-obs-live.gif) |

The team cards and scoreboards sit neatly on the left and right without covering any slide content:

![OBS Live View in Game](docs/media/obs-safezone-overview.png)

> [!TIP]
> **Starter Template & Inspiration:** The included PowerPoint deck ([`presentation/Beat-the-Newlyweds-Template.pptx`](presentation/Beat-the-Newlyweds-Template.pptx)) is intentionally a **starter kit with 5 example games and just a few sample rounds**. For your real wedding show, be sure to **add more rounds per game** (typically 6–10) and tailor games and prompts to the **couple's hobbies, trips, friends, and inside jokes**. You'll find dozens of ready-to-use ideas and variants in **[docs/GAMES-AND-IDEAS.md](docs/GAMES-AND-IDEAS.md)**.

---

## Two Ways to Get Started

### Option A: PowerPoint Only (~10 Minutes)

Perfect if you want zero extra tech setup and keep score on a flipchart or whiteboard:

1. Open [`presentation/Beat-the-Newlyweds-Template.pptx`](presentation/Beat-the-Newlyweds-Template.pptx) in Microsoft PowerPoint.
2. Add your own rounds (`Ctrl + D` to duplicate any slide) and drop in your photos for the *Photo Quiz* (`Insert → Pictures`).
3. Use **New Slide** anytime to add extra prompt, quiz, rules, or game-intro slides in the matching show design.
4. Press `F5` to present — animations and embedded show sounds trigger automatically.

Step-by-step instructions are in **[docs/GUIDE.md](docs/GUIDE.md)**.

### Option B: Full TV-Style Live Show with OBS Studio

With [OBS Studio](https://obsproject.com/), you overlay team portraits, big back-row-readable scoreboards, 4-round trackers, sound effects, and background music live over your PowerPoint presentation.

The included 1-click setup script configures OBS scenes, the Python score controller, and US/International QWERTY shortcuts automatically:

```powershell
# Windows (PowerShell)
.\tools\setup-obs.ps1
```

```bash
# macOS / Linux (Bash)
./tools/setup-obs.sh
```

After that, only three quick steps remain in OBS:
1. **Add the couple's photo:** Double-click `Newlyweds Photo` (bottom right) in the `Game Layout` scene and pick a photo of the newlyweds.
2. **Pick your PowerPoint display:** In scene `Monitor / PPT`, point `Display Capture` to the monitor running PowerPoint full-screen (`F5`). *(Laptop pro tip: With a **virtual display**, you can run PowerPoint Presenter View on the left half of your laptop, OBS on the right half, and send the finished TV show to the projector over HDMI — see the OBS guide below.)*
3. **Send to projector:** Set your OS display mode to **Extend** → right-click the OBS preview → **Fullscreen Projector (Preview)** → choose your projector.

Everything on **display setup, virtual monitors, QWERTY shortcuts (with keyboard map), scenes, and live show cues** is in **[docs/OBS-OPERATOR-GUIDE.md](docs/OBS-OPERATOR-GUIDE.md)**.

---

## Starter Games Included (for Inspiration)

The 5 sample games showcase different game formats — swap them freely or expand them with custom rounds:

1. **Spot the Group** *(1 point · Audience: 2–5 guests guessing + everyone standing up)*
2. **Photo Quiz** *(2 points · Audience: 2–5 guests · photo collages with click-to-reveal answers)*
3. **Gummy Bear Catch** *(3 points · Audience: 2 guests · skill-game example: toss & catch with your mouth)*
4. **Crowd Sense** *(4 points · Audience: 10 guests up front + guessing team of 3–5 guests)*
5. **Couple Trivia** *(5 points · Audience: 1 real couple, ideally married for many years)*

Dozens of extra questions, hobby-game ideas, buzzer rules, tie-breakers, and prep tips live in **[docs/GAMES-AND-IDEAS.md](docs/GAMES-AND-IDEAS.md)**.

---

## Using Your Own Custom Sounds & Music (Optional)

The public kit works out of the box with included sound effects, stingers, and three full-length background music tracks. If you want to plug in **your own locally owned audio files** for a private celebration, [`tools/apply-custom-audio.ps1`](tools/apply-custom-audio.ps1) (or [`.sh`](tools/apply-custom-audio.sh)) converts and injects them into local gitignored copies of PowerPoint and OBS in one command:

```powershell
.\tools\apply-custom-audio.ps1 --init
# Drop your own MP3/WAV files into custom-audio/, then run:
.\tools\apply-custom-audio.ps1 custom-audio\
```

Full details and audio source notes are in **[docs/OBS-OPERATOR-GUIDE.md](docs/OBS-OPERATOR-GUIDE.md)** and **[docs/MEDIA-SOURCES.md](docs/MEDIA-SOURCES.md)**.

---

## Documentation at a Glance

| Guide | What's Inside |
|---|---|
| **[docs/GUIDE.md](docs/GUIDE.md)** | Quick-start guide for customizing PowerPoint and rehearsing the show |
| **[docs/OBS-OPERATOR-GUIDE.md](docs/OBS-OPERATOR-GUIDE.md)** | OBS operator manual: couple photo, `Monitor / PPT`, virtual display setup, QWERTY shortcuts, live runbook & custom audio |
| **[docs/GAMES-AND-IDEAS.md](docs/GAMES-AND-IDEAS.md)** | Big library of game ideas, ready-to-use prompts, buzzer/lockout rules, hobby games & equipment checklist |
| **[docs/PRIVACY-CHECKLIST.md](docs/PRIVACY-CHECKLIST.md)** | Checklist for private photos and guest consent before sharing anything |
| **[docs/LEGAL-AND-LICENSES.md](docs/LEGAL-AND-LICENSES.md)** & **[docs/MEDIA-SOURCES.md](docs/MEDIA-SOURCES.md)** | License & audio source overview *(not legal advice)* |

---

## License & Credits

Original code, documentation, PowerPoint template, studio backgrounds, OBS overlays, and synthesized SFX/stingers are licensed under the **[MIT License](LICENSE)**. The three bundled background music tracks (`assets/audio/music-*.mp3`) are by **Kevin MacLeod** ([incompetech.com](https://incompetech.com/)) under **CC BY 4.0** (see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and [ASSET_LICENSE.md](ASSET_LICENSE.md)).
