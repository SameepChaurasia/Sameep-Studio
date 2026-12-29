# Which computer do I need?

The studio draws web pages and turns them into video. That is work for the processor and for memory; a graphics card helps but is not required.

| | Works | Comfortable | Everything at home |
|---|---|---|---|
| Processor | 4 cores | 6 to 8 cores | 8 cores or more |
| Memory | 8 GB | 16 GB | 32 GB |
| Graphics | none needed | NVIDIA with 4 GB or more | NVIDIA RTX with 12 GB or more |
| Free space (SSD) | 10 GB | 50 GB | 200 GB |
| System | Windows 10/11, macOS 13+, Linux | the same | Windows or Linux with NVIDIA |
| Good for | Shorts, first videos | daily Shorts, long videos | cloned voice, AI pictures and clips without Kaggle |

**Measured:** on a laptop with a GTX 1650 Ti (4 GB) and 16 GB memory, a 22 second vertical Short took 1 minute 21 seconds in final quality, voice already made. Expect about 3 to 4 minutes of work per minute of film on such a machine, and more without a graphics card. The studio was developed and tested on Windows 11. macOS and Linux use the same code paths but have not been tested by us yet; please report what you find.

## What each part of the studio needs

| Part | No graphics card | 4 GB card | 8 GB card | 12 GB card or more |
|---|---|---|---|---|
| Scenes, captions, sound, music mix | yes | faster | faster | faster |
| Kokoro voices, word times | yes | yes | yes | yes |
| Your cloned voice (VoxCPM2) | on Kaggle | on Kaggle | at home | at home |
| AI pictures (SDXL) | on Kaggle | on Kaggle | possible, not included | possible, not included |
| AI music (ACE-Step), AI clips (Wan 2.1) | on Kaggle | on Kaggle | on Kaggle | possible, not included |

"On Kaggle" means a free graphics card in a data centre: [kaggle/README.md](../kaggle/README.md). "Not included" means the models can run there, but the studio only ships the Kaggle way.

## What makes the biggest difference

In this order:

1. **An SSD with free space.** A minute of final video takes around 80 MB, and the working files take several times as much.
2. **16 GB of memory.** Below that, close the browser while rendering.
3. **An NVIDIA card** (GTX 16 series or newer). The studio finds its video encoder by itself.
4. **A card with 8 GB or more.** Now your cloned voice runs at home and you no longer depend on Kaggle or on the internet.
5. **More processor cores.**

An Apple computer with an M chip is quick at drawing. The cloned voice then runs on Kaggle, because the local setup is made for NVIDIA cards.

## Small computer? Do this

- `studio make S001 --fast` for looking, without `--fast` only for the final file.
- `studio check S001 --no-pictures` checks the script in seconds.
- Prefer flat scenes (`story_stage`, `price_tag`, `guess_first`). The 3D scenes with physics and `"post"` effects cost the most.
- Keep laptops plugged in and on a hard surface.
- Long film? Start it in the evening. If it is interrupted, the same command goes on where it stopped.
