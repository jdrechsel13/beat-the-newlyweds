# Quick-Start Guide

This guide walks you step by step through preparing your **“Beat the Newlyweds”** wedding game show — whether you use PowerPoint alone or the full OBS Studio broadcast setup.

---

## First Things First: The Deck Is a Starter Template

[`presentation/Beat-the-Newlyweds-Template.pptx`](../presentation/Beat-the-Newlyweds-Template.pptx) ships with **5 example games and just a few sample rounds** to spark ideas. For an unforgettable 45–60 minute show, plan to:

- **add more rounds per game** (usually 6–10 prompts or photos — just press `Ctrl + D` to duplicate a slide and increment the round number),
- **swap or rename games** to match the **couple's hobbies, travels, work, and friend group** (plenty of ready-to-use ideas in [GAMES-AND-IDEAS.md](GAMES-AND-IDEAS.md)),
- **drop in personal photos** for the *Photo Quiz* (use approved photos only!).

---

## 1. Customize PowerPoint (~10–30 Minutes)

1. Open [`presentation/Beat-the-Newlyweds-Template.pptx`](../presentation/Beat-the-Newlyweds-Template.pptx) in Microsoft PowerPoint.
2. Under **Home → New Slide**, you have **7 matching master layouts**:
   - `01 Show Logo (Intro & Closing)`
   - `02 Game Intro`
   - `03 Game Rules (OBS-safe)`
   - `04 Prompt / Statement (OBS-safe)`
   - `05 Quiz with Reveal (OBS-safe)` *(click-to-reveal answer built in)*
   - `06 Photo Quiz (OBS-safe)` *(click-to-reveal answer built in)*
   - `07 Intermission`
3. **Add photos (*Photo Quiz*):** Choose **Insert → Pictures**, place your photo or collage inside the gold frame, then delete the dashed placeholder box behind it. Edit the green answer bar at the bottom (during the live show it appears on your next click!).
4. **Add more rounds:** Select any round slide, press `Ctrl + D`, change `ROUND 4` to `ROUND 5`, and enter your new prompt.
5. **Rehearse:** Press `F5` and click through from start to finish. All logo animations and embedded show stingers play automatically.

*(Tip: Rules slides are optional — if your host prefers explaining rules verbally, right-click any rules slide and select **Hide Slide**.)*

---

## 2. Optional: Set Up OBS Studio in One Click

To overlay team photos, big live scoreboards, 4-round score strips, sound effects, and background music on top of PowerPoint:

1. Install [OBS Studio](https://obsproject.com/) (version 30+).
2. Run the 1-click setup script in the project folder:
   - **Windows (PowerShell):** `.\tools\setup-obs.ps1`
   - **macOS / Linux (Bash):** `./tools/setup-obs.sh`
   This installs the scene collection, resolves local file paths, preloads `scripts/beat_the_newlyweds_controller.py`, and configures all US/International QWERTY hotkeys automatically.
3. Open OBS and complete the final 3 steps:
   - **Add the couple's photo:** In `Game Layout`, double-click `Newlyweds Photo` → pick your photo.
   - **Select your PowerPoint display:** In `Monitor / PPT`, double-click `Display Capture` → pick the display running PowerPoint (`F5`).
   - **Send to projector:** Set Windows/macOS displays to **Extend** → right-click the OBS preview → **Fullscreen Projector (Preview)** → choose your projector.

Full instructions — including the **Virtual Display 3-Screen Laptop Pro Tip** and **QWERTY keyboard map** — are in **[OBS-OPERATOR-GUIDE.md](OBS-OPERATOR-GUIDE.md)**.

---

## 3. Optional: Plug In Your Own Local Audio

The public version includes original SFX/stingers (MIT) plus three background music tracks (CC BY 4.0). To use your own private audio files locally:

```powershell
.\tools\apply-custom-audio.ps1 --init
# Put your MP3/WAV files in custom-audio/, then:
.\tools\apply-custom-audio.ps1 custom-audio\
.\tools\setup-obs.ps1
```

The generated files (`presentation/Beat-the-Newlyweds-Custom.pptx` and `obs/Beat-the-Newlyweds-Custom.json`) are listed in `.gitignore` and always stay strictly local.

---

## 4. Dress Rehearsal Checklist

- Test laptop, projector/HDMI cable, and venue audio ahead of time (ideally the day before).
- Check readability from the back row of the room.
- Keep a backup copy of your finished PowerPoint deck on a USB drive.
- Assign **one person to host on the mic** and **one person to run PowerPoint & OBS** calmly behind the scenes.
