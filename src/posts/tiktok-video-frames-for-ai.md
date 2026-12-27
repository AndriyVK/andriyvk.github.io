title: Frames from a TikTok link for AI analysis - one API call, scene by scene
description: Paste a TikTok link and get a still frame at every scene change, with timecodes and one contact sheet - ready for a vision model or an n8n workflow. A real run on a NASA TikTok, with the price.
date: 2026-12-23
lang: en
slug: tiktok-video-frames-for-ai
pair: kadry-z-tiktok-dlia-shi
---
To let an AI model "watch" a TikTok, you first need its frames: a vision model takes pictures, not a page link. This
guide turns a TikTok link into a frame at every scene change, with timecodes, in one API call. The run below is from
23 December 2026.

> Disclosure: I built the tool used here, [Video Frame Extractor](https://apify.com/ai_admin/video-frame-extractor)
> on Apify.

## The call

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("ai_admin/video-frame-extractor").call(run_input={
    "sources": [{"url": "https://www.tiktok.com/@nasa/video/7698805564884733198"}],
    "mode": "scenes",          # a frame at every scene change
    "skipBlankFrames": True,   # no black or flat fades
    "maxWidth": 720,           # smaller images for the model
    "contactSheet": True,      # one image with all frames, free
})
for item in client.dataset(run.default_dataset_id).iterate_items():
    print(item["sceneCount"], item["contactSheetUrl"])
    for f in item["frames"]:
        print(f["timecode"], f["url"])
```

A public TikTok link goes in as it is. Public Facebook videos and direct video files (MP4, MOV, WebM and others) work
the same way, and so do share links from Google Drive and Dropbox with access set to "Anyone with the link".

## The real output

```text
duration: 45.8 s   1080 x 1920   frames: 27   sceneCount: 27   run: 37 s
00:00:00.700  00:00:03.467  00:00:04.600  00:00:05.533  00:00:07.767  ...  00:00:44.133
```

The top of the contact sheet that came back with the run (video: NASA):

![Contact sheet: frames from a NASA TikTok with timecodes](/assets/img/tiktok-frames-nasa.jpg)

Each frame has its own URL, its time and its scene number, so a model's answer can point back to the exact moment in
the video.

## Into a vision model or n8n

- **One request per video:** send `contactSheetUrl` to a vision model and ask what happens in the video - one image
  holds the whole story with timecodes.
- **One request per scene:** loop over `frames` when you need details from each shot, such as text on screen.
- **n8n or Make:** call the Actor from the Apify node with the same input; the frame URLs go straight into the next
  node.
- **AI agents:** `https://mcp.apify.com?tools=ai_admin/video-frame-extractor` with your Apify token adds it as an MCP tool.

Fewer frames are one setting away: `"mode": "count", "frameCount": 6` gives six evenly spaced frames,
`"mode": "interval"` gives one every N seconds.

## Price

By the price list: $0.0025 per frame on the free plan ($0.002 and $0.0015 on paid plans), plus $0.001 per started
minute in scene mode. The contact sheet is free. The run above - 27 frames from a 46-second TikTok - is about
$0.069 on the free plan; six frames in count mode would be $0.015.

## Try it in two minutes

1. Open [Video Frame Extractor](https://apify.com/ai_admin/video-frame-extractor) and press **Try for free**.
2. Paste a TikTok link into **Video URLs**, choose the mode **Scene changes** and press **Start**.
3. Apify's free plan includes $5 of usage every month - enough for your own videos.

Which TikTok would you hand to an AI first?

**About the author.** I am a developer from Ukraine, and I build this tool myself. I also run [LadomSoft](https://ladomsoft.com.ua/), my own app store: [Video Frame Extractor](https://ladomsoft.com.ua/product/apify-video-frame-extractor/) has a page there, in Ukrainian.
