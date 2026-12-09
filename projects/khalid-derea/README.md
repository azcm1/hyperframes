# Khalid Al Derea booth interviews — 7 question videos

Ad series for شركة خالد درع الدرع وشريكه, filmed 2026-12-08 at their exhibition booth.
14 DJI clips (0254–0267, release `cc1212` of `azcm1/cc1212-footage.`). Every guest answered the same 7 questions,
so each video is a montage of one question across all guests.

| Video         | Question                                | Opens on                                                           |
| ------------- | --------------------------------------- | ------------------------------------------------------------------ |
| 1-food        | لو بتاكل أكلة وحدة طول عمرك؟            | بن قاسم (0267)                                                     |
| 2-supermarket | وش أول شي تاخذه بالسوبر ماركت؟          | "ثوم!" (0260), then بن قاسم                                        |
| 3-tea-coffee  | شاهي ولا قهوة؟ (live score)             | بن قاسم "مع الحزبين"                                               |
| 4-rice        | كم حبة رز بالصورة؟ (guesses low → high) | "فوق المليون" (0257)                                               |
| 5-differences | وش الفرق بين الصورتين؟                  | "القمر" (0263, 0264)                                               |
| 6-milk        | كم حليب في الصورة؟                      | "حليب حليب حليب…" (0257)                                           |
| 7-founded     | متى تأسست شركة خالد الدرع؟              | every answer, the 1992 reveal, then the company's own words (0266) |

## Rebuild

Footage lives outside the repo (`/home/user/khd/raw/<clip>.mp4`, symlinks to the downloaded release assets).

```bash
python3 tools/tx.py 0254 … 0267   # faster-whisper medium, Arabic → transcripts
python3 tools/mkspec.py            # which answer goes where, corrected captions → spec.json
python3 tools/gen.py [slug]        # cut + concat footage, write v_<slug>/ HyperFrames projects
python3 tools/verify.py <slug>     # re-transcribe each cut to confirm it holds the intended words
cd v_<slug> && npx hyperframes render -q looks --max-bitrate 10M -o out.mp4
```

Cut points snap to the quietest 10 ms near each requested time, except where two pieces of one clip meet.
Challenge cards (`cards/`) are the person's own designs, shown full frame while the host asks.
