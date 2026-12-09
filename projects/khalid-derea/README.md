# Khalid Al Derea booth interviews — 7 question videos

Ad series for شركة خالد درع الدرع وشريكه, filmed 2026-12-08 at their exhibition booth.
14 DJI clips (0254–0267, release `cc1212` of `azcm1/cc1212-footage.`). Every guest answered the same 7 questions,
so each video is a montage of one question across all guests.

Each video opens on the host asking the question, then only the guests' own answers (the host's echoes are cut out).
No brand outro: each video ends on its last answer.

| Video         | Question                                | Opens on                                                |
| ------------- | --------------------------------------- | ------------------------------------------------------- |
| 1-food        | لو بتاكل أكلة وحدة طول عمرك؟            | بن قاسم (0267)                                          |
| 2-supermarket | وش أول شي تاخذه بالسوبر ماركت؟          | بن قاسم (0267)                                          |
| 3-tea-coffee  | شاهي ولا قهوة؟ (live score)             | the older lady (0257)                                   |
| 4-rice        | كم حبة رز بالصورة؟ (guesses low → high) | 0259, ends on "فوق المليون" (0257)                      |
| 5-differences | وش الفرق بين الصورتين؟                  | 0263                                                    |
| 6-milk        | كم حليب في الصورة؟                      | 0260 counting to 13                                     |
| 7-founded     | متى تأسست شركة خالد الدرع؟              | wrong guesses fast, right ones, then the company (0266) |

## Rebuild

Footage lives outside the repo (`/home/user/khd/raw/<clip>.mp4`, symlinks to the downloaded release assets).

```bash
python3 tools/tx.py 0254 … 0267   # faster-whisper medium, Arabic → transcripts
python3 tools/mkspec.py            # which answer goes where, corrected captions → spec.json
python3 tools/gen.py [slug]        # cut + concat footage, write v_<slug>/ HyperFrames projects
python3 tools/verify.py <slug>     # re-transcribe each cut to confirm it holds the intended words
cd v_<slug> && npx hyperframes render -q looks --max-bitrate 10M -o out.mp4
```

Cut points snap to the quietest 10 ms near each requested time, except where two pieces of one clip meet or a piece is marked `exact`.
Whisper's word times drift by up to a second, so the answers in the rice, milk, founded and tea videos were cut from
`tools/speaker/regions.py`: it splits a window into speech bursts and labels each one host or guest by comparing its
log-mel shape with the host's own questions and the guest's earlier answers in the same clip. The host repeats every
answer, so this is what keeps his repeats out.
Challenge cards (`cards/`) are the person's own designs, shown in a white rounded box (`tools/boxes.py`) for the whole video, its bottom at y≈1560 so it stays clear of the TikTok/Instagram caption and username area.
