title: Video frames for thumbnails, AI vision and n8n - 4 Apify tools compared on the same video
description: Three practical jobs for frames from video - a thumbnail grid, scene frames for an AI vision model and a no-code flow in n8n or Make - and four frame extractors on Apify run on the same trailer, with frame counts, black frames, run time and the price of that one video.
date: 2026-12-16
lang: en
slug: video-frames-thumbnails-ai-n8n-compared
pair: kadry-z-video-praktyka-porivniannia
---
Most jobs that need frames from a video come down to three: a thumbnail grid for a catalogue, a short set of
frames for an AI vision model, and the same step inside a no-code flow. This post shows each one with real output,
then runs four frame extractors from the Apify Store on the same video and compares what came back. All runs are
from 16 December 2026.

> Disclosure: I built one of the tools, [Video Frame Extractor](https://apify.com/ai_admin/video-frame-extractor).
> The others are listed with their names and prices as the Store showed them on the same day.

## 1. A thumbnail grid in one call

For a preview you usually want N frames spread evenly over the video, small enough for a web page, and one image
with all of them. On the 52-second [Sintel](https://durian.blender.org/) trailer:

```json
{
  "sources": [{"url": "https://api.apify.com/v2/key-value-stores/FloomuI2DrQCJazY8/records/sintel-trailer-480p.mp4"}],
  "mode": "count",
  "frameCount": 4,
  "maxWidth": 640,
  "skipBlankFrames": true,
  "contactSheet": true
}
```

The four frames came back at 00:00:06.526, 00:00:19.578, 00:00:32.630 and 00:00:45.682 - the middle of each quarter
of the video - plus a contact sheet link for the whole set. The contact sheet is free.

## 2. Frames for an AI vision model

Vision models work with images, so a video has to become frames first. One frame per scene is usually enough to
describe the video, find a product or read on-screen text. Two settings matter: `mode: "scenes"` to get one frame
per cut, and `skipBlankFrames` so fades and black inserts do not reach the model.

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("ai_admin/video-frame-extractor").call(run_input={
    "sources": [{"url": "https://example.com/your-video.mp4"}],
    "mode": "scenes",
    "skipBlankFrames": True,
})
frames = [f["url"] for item in client.dataset(run.default_dataset_id).iterate_items()
          for f in item["frames"]]
# pass `frames` to the vision model of your choice as image URLs
```

On the Sintel trailer this gives 7 frames, each with its timecode, so the model's answer can point back to a moment
in the video.

Scene mode also returns the scenes themselves - start, end and length of each, cut by cut - and every frame says
which scene it belongs to. The trailer has 7 scenes, from 0-16.5 s to 28-52.208 s. One of them:

```json
{"index": 3, "start": 17.5, "end": 23.792, "duration": 6.292, "frameIndex": 3, "frameTime": 19.5}
```

The scene starts at the cut (17.5 s); its frame is at 19.5 s because the frame at the cut was black and was skipped.
Handy for editing a video or for getting the model's answer scene by scene. The scene list is free.

## 3. The same step in n8n or Make

No code needed: an HTTP Request node (n8n) or HTTP module (Make) calls the Actor and waits for the result in one
request.

- Method: `POST`
- URL: `https://api.apify.com/v2/acts/ai_admin~video-frame-extractor/run-sync-get-dataset-items`
- Header: `Authorization: Bearer <YOUR_APIFY_TOKEN>`
- Body (JSON): the input from section 1 or 2.

The response is a list with one record per video; `frames[].url` and `frames[].timecode` go straight to the next
step - a spreadsheet, a CMS, a vision model. The 4-frame call above returned in about 18 seconds.

## Four tools, one video

The same trailer (52 s, 854 x 480) in scene mode with the default sensitivity of each tool. A frame counts as black
when it is almost one flat dark colour.

| Tool | Frames | Black frames | Run time | Price of this video by price list (paid plan) |
|---|---|---|---|---|
| [ai_admin/video-frame-extractor](https://apify.com/ai_admin/video-frame-extractor) | 7 | 0 | 10.8 s | $0.015 |
| automation-lab/video-thumbnail-frame-extractor | 7 | 3 | 17.2 s | $0.015 |
| seemuapps/video-frame-extractor | 7 | 3 | 13.1 s* | $0.29 |
| frameprobe/video-scene-splitter | 5 | 0 | 8.3 s | $0.03 |

*\* seemuapps did not read the first link, so it ran on the same trailer from media.w3.org; its time is measured on
that source. Prices are computed from each tool's price list on 16 December 2026, Bronze plan.*

![The same 7 scene changes: black frames without a blank-frame check, scene frames with skipBlankFrames](/assets/img/frames-blank-vs-skip.jpg)

*Top: a tool without a blank-frame check. Bottom: Video Frame Extractor with `skipBlankFrames`. Sintel, (c) Blender
Foundation, durian.blender.org, CC BY 3.0.*

What the numbers mean:

- **Black frames from two competitors cost twice.** Three tools found the same 7 scene changes. Two competitors returned the frames at 0, 17.5
  and 28 seconds as pure black - the trailer has black frames right at those cuts. You pay for those frames, and you have to
  filter them out before a thumbnail page or a vision model. With `skipBlankFrames` Video Frame Extractor takes a frame
  a moment later in the same scene (2, 19.5 and 28.7 seconds above) - the check itself is free.
- **Look at the whole price list, not the frame price.** Three of the four charge $0.0014-0.002 per frame, but the
  totals for this one video differ by about 20 times. seemuapps adds $0.06 per downloaded megabyte: this 4.76 MB trailer would cost $0.29 by its price list, and
  the same rate on a 100 MB video adds $6 for the download alone. frameprobe charges $0.01 per run and $0.02 per
  minute of video.

Video Frame Extractor costs $0.0015-0.002 per saved frame on paid plans ($0.0025 on the free plan) and $0.001 per started
minute of video analysed in scene mode. No fee per video, per megabyte or for the contact sheet: a fair price with
no hidden extras.

## Try it in two minutes

1. Open [Video Frame Extractor](https://apify.com/ai_admin/video-frame-extractor) and press **Try for free**.
2. The input is already filled with a working example: press **Start**, or put in links to your own videos.
3. Apify's free plan includes $5 of usage every month - enough to test it on your own videos.

More about the five modes and the contact sheet: [Extract frames from video by API](/extract-frames-from-video-api/).
What would you send the frames to first - a catalogue, a vision model or a flow? Tell me in the comments.

**About the author.** I am a developer from Ukraine, and I build this tool myself. I also run [LadomSoft](https://ladomsoft.com.ua/), my own app store: [Video Frame Extractor](https://ladomsoft.com.ua/product/apify-video-frame-extractor/) has a page there, in Ukrainian.
