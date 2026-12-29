# Free graphics cards on Kaggle

Some AI models need a bigger graphics card than most laptops have. [Kaggle](https://www.kaggle.com) lends one for free: about 30 hours a week, two cards with 16 GB each. Kaggle can change that at any time; your current limit is shown on its settings page.

> **Honest note:** the notebooks have been used for real videos. The one command below that sends jobs to them was rewritten for this studio and has not been run against Kaggle yet. Start with a tiny job.

## Set up once

1. Make an account and verify your phone number: [kaggle.com/settings](https://www.kaggle.com/settings). Without it there is no graphics card and no internet in the notebook.
2. On the same page, under "API", create a token.
3. Write both into `.env`: `KAGGLE_USERNAME=` and `KAGGLE_API_TOKEN=`.

## Use it

```
.\studio kaggle images jobs/pictures/job.json jobs/pictures/result
```

The command sends the job, waits and brings the files back. Job and notebook are **private** in your own account. Only files that the job names leave your computer. The first run of each kind downloads its model, which takes a few minutes.

| Kind | What you get | Model |
|---|---|---|
| `voice` | narration in your cloned voice. You do not need to write this job: set `"engine": "clone"` in `channel.json` ([how](../docs/CHANNELS.md)) | VoxCPM2 |
| `images` | realistic pictures, 1080 x 1920 or 1920 x 1080 | RealVisXL, Real-ESRGAN |
| `music` | instrumental tracks | ACE-Step 1.5 |
| `video-fast` | 5 second clips from text | Wan 2.1 |
| `clips` | clips from your own pictures, for two graphics cards | Wan 2.2, LTX-Video |
| `keyframes` | pictures in several styles, also changed from a picture of yours | FLUX.1 schnell, Qwen-Image, DreamShaper XL |
| `flux` | fast pictures that can keep the same character | FLUX.2 klein |
| `voice-long` | like `voice`, for very long jobs | VoxCPM2 |
| `video` | clips from text or from one of your pictures, slower | Wan 2.2, Wan 2.1, Stable Video Diffusion |

## Jobs

**Pictures**

```json
{
  "style_suffix": "soft morning light, 35mm photo",
  "negative": "text, watermark, extra fingers",
  "shots": [
    { "id": "harbour", "prompt": "a small fishing harbour at dawn, wooden boats", "aspect": "landscape", "count": 2, "seed": 7 }
  ]
}
```

**Music**

```json
{ "tracks": [{ "id": "calm", "caption": "calm ambient pad, warm, no drums, no melody in front", "duration": 120, "count": 2 }] }
```

**Clips**

```json
{ "clips": [{ "id": "waves", "prompt": "slow waves on black sand, overcast, camera low and still", "aspect": "portrait", "seed": 3 }] }
```

`clips` has the same form with an `"engine"` (`wan22_ti2v` or `ltxv_13b_distilled`), an `"image"`, `"width"`, `"height"` and `"frames"` for each clip. `keyframes` and `flux` take `{ "items": [{ "id", "prompt", "seed", "width", "height" }] }`; a `keyframes` item also names its `"engine"`. The first cell of each notebook explains every setting.

For `video` a clip may have `"image": "boat.png"` (the file lies beside `job.json`) and `"motion"`.

Put the results into the `media` folder of your video, and mark AI pictures where a platform asks for it.
