# Brown Mountain social media agent

Drop in your camera roll. Get back a month of reels, carousels and combo posts,
one a day, with captions written the way you talk.

## How you use it

1. **Export your footage into one folder.** On your iPhone or Mac, select the
   photos and videos from a weekend (or the whole camera roll) and export them
   to a folder. Choose "Most Compatible" or keep the originals, both work.
2. **Tell Claude:** "Run the social agent on this folder" and give it the
   folder. Claude looks at every photo and clip, tags what's in it, plans the
   month and renders every post.
3. **Open `out/index.html`.** Every day is there: the video or slides, the
   caption with a copy button, and anything you need to check (like a guest's
   face up close).
4. **Schedule it.** In Meta Business Suite, upload the reel or slides, paste
   the caption, add a song from Instagram's library, and schedule. Do a week
   at a time in about 20 minutes.

## What it makes

| Day | Format | Why |
| --- | --- | --- |
| Mon, Wed, Fri, Sun | Reel | Reels are what reach new people (68K of last month's views, mostly non followers). |
| Tue, Sat | Carousel | Carousels get saved. Saves tell Instagram a post is worth showing. |
| Thu | Combo | A carousel that mixes video and photo slides. |

There are 14 reel ideas, 7 carousels and 4 combos built from your story: the
multi day wedding, being present and unplugged, the river (tubes, kayaks,
canoes and paddleboards included), the setup team on day one, bartenders and
cleanup included, the farm and the animal feed at check in, 85 people sleeping
on site, the comped honeymoon cottage and the farewell breakfast.

## Things to know

- **It only says true things.** A scene that says "Kayaks" will only ever use
  footage of kayaks. If you don't have the shot yet, that post waits and you get
  a shot list instead of a fake.
- **It doesn't post for you yet.** Instagram needs a business API setup for
  that. Scheduling a week in Business Suite is quick, and it's where you add
  music anyway.
- **Music is added in the app.** Business accounts can only use Instagram's
  commercial sound library. The "Time slows down" reels use the real creek
  sound from your clips.
- **Guest faces.** Anything with guests up close gets flagged so you can make
  sure you have their OK.

## For Claude

See [AGENT.md](AGENT.md) for the step by step playbook.

## Setup on a new computer

Needs Python 3.10+ and ffmpeg.

```
brew install ffmpeg            # Mac
pip3 install -r requirements.txt
```

Fonts (Oswald, Manrope, Gloock) are bundled under the SIL Open Font License.
