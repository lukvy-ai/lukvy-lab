# Results in detail (Nano Banana 3, December 9–10, 2026)

Numbers come from my measurement script and my own reading of each image. "Prediction" is what I wrote down before generating the first image, except for the extra runs added during the test (1b, 5b and the repeated edits), whose predictions I wrote before running those extra runs. Each prompt ran 1–3 times, so these are observations, not statistics. Prompts are listed in [README.md](README.md#prompts-as-sent-in-japanese).

Models: Nano Banana 3 (`gemini-nano-banana-3`) and Nano Banana 2.1 (`gemini-nano-banana-2.1`) through the Gemini API, thinking level "medium" (the default). "Gemini app" means one human tester using the Gemini web app; the app's answer said it used Nano Banana 3, which I did not confirm.

## How I measured

The scripts read the PNGs as returned by the API (app images: JPEG, shrunk to 1024 px where needed).

| Feature | What I measured | Pass line (decided before the test) |
|---|---|---|
| 1. Transparent background | Is the PNG RGBA? **Stray pixels:** share of all pixels in the image that have alpha 16 or more and are farther than 16 px from the solid part (alpha 128 or more). **Halo:** average brightness of the edge pixels (alpha 16–239) minus the average brightness of the fully solid pixels (alpha 240 or more) within 4 px of the edge. **Semi-transparent share:** edge pixels (alpha 16–239) / all object pixels (alpha 16 or more). Brightness = 0.299 R + 0.587 G + 0.114 B | RGBA, stray pixels under 0.1%, halo 40 or less. (For glass and steam, 20% or more semi-transparent was my prediction line, not a pass line.) |
| 2. Color code | Median color of a band around the border (6% of each side), compared with the requested color by CIEDE2000 (ΔE00) | ΔE00 under 2 |
| 3. Font name | Placed side by side with the same text drawn from the real font file and judged by me by eye. Added later: ink overlap (IoU), see below | Looks like the same font, and every character is right |
| 4. Japanese text | Read each image enlarged, character by character. Exact match = not one character wrong or added. Character error rate = wrong, missing or added characters / characters in the text | Exact match |
| 5. Edit | The edit box and the mask were fixed after seeing each scene, before editing. **Far area:** outside the box widened by 15% of the image width (left and right) and 15% of the image height (top and bottom). A pixel "changed" if any of R, G, B differs by more than 12 (out of 255). Whole-image shift by phase correlation | Words only: far area under 0.5% changed, and the object really changed (by eye). Mask: far area under 0.1% |
| 6. Layers | Posters I built from earlier images, so the right answer for each object and title is known. A returned layer that is 98% or more opaque counts as the background. For each answer object: the returned layer with the highest IoU (alpha 128 or more), and the distance between the two centers (mean x, y of the alpha-128 pixels). The 9 scored items are 2 objects and 1 title on each of 3 posters; the titles were also read by eye | IoU 0.9 or more and center shift within 10 px |

Before running, I checked the layer measure on the right answers: IoU 1.0 and shift 0. Moving a plant by 40 px dropped IoU to 0.45; scaling a ring by 1.2 dropped it to 0.41.

## 1. Transparent background (1K)

Ring, cat sticker, glass of water, teacup with steam, plant with thin leaves.

| | Result | Prediction |
|---|---|---|
| `background: "transparent"`: returned RGBA PNG | 10/10 | 10/10 |
| `background: "auto"` (only the prompt asks for transparency): returned RGBA PNG | 5/5 | 3/5 |
| Pass (RGBA, stray pixels under 0.1%, halo 40 or less), `"transparent"` | 6/10 | — |
| Pass, `"auto"` | 3/5 | — |
| Glass and steam (4 images, `"transparent"`): 20% or more of the object semi-transparent | 0/4 | 2/4 |

- My failure line was "7/10 or fewer passes means transparency is not as good as claimed", and 6/10 hits it. But the 4 failed images (2 teacups, 2 plants) looked cleanly cut out when I placed them on navy. The check counted the requested semi-transparent steam as stray pixels and the bright edges of thin leaves as a halo. I count the visual result as the main one.
- Glass: the glass and the water were painted in an opaque whitish color, and the background did not show through (semi-transparent share of the object: 0.8%). Steam was see-through (9.7% semi-transparent in the second teacup).

### 1b. Nano Banana 2.1, same prompt (`"auto"`, ring and cat)

| | Result | Prediction |
|---|---|---|
| Returned RGBA PNG | 0/2 | 0/2 |
| Painted a checkerboard as a fake transparent background | 1/2 (ring) | 1 or more of 2 |

- The ring got a gray checkerboard; the answer text said it placed the ring on a checkerboard that represents transparency. The cat got a white background; the answer text said it used white to make cutting out easy.
- So, within these 2 images, a real transparent background is new in Nano Banana 3.

### Gemini app (1 request: ring)
Saved as an RGBA PNG. Stray pixels 0, halo 12.9 (inside the pass line).

## 2. Color by hex code (5 colors × 2 = 10 images, 1K)

| | Result | Prediction |
|---|---|---|
| Median ΔE00 (CIEDE2000) between the border color and the requested color | 0.49 | about 4 |
| ΔE00 under 2 | 10/10 | 3/10 |
| ΔE00 over 10 | 0/10 | 1/10 |

- The fill was flat (flatness 1.00). In the one image I checked by eye, the hex code written in the middle was also right.
- My line "7/10 or more under 2 means hex codes really work" was reached.
- Gemini app (1 request, #1F6FB2): border color #206FB2, ΔE00 0.08. Saved as JPEG.

## 3. Font by name (3 fonts × 2 = 6 images, 2K)

The prompt had only the font name (no reference image).

| | Result | Prediction |
|---|---|---|
| Looks like the named font | 6/6 | 3/6 |
| All characters right | 6/6 | — |
| Ink overlap (IoU) with the named font (added after seeing the results) | 0.86–0.92 | — |
| Ink overlap with the other two fonts | 0.39–0.57 | — |

How the overlap was measured: I took the dark pixels (gray level under 128) of the generated image and of the real-font image, cropped each to its ink bounding box, resized the real-font ink to the generated box, and divided the overlap by the union (IoU).

- Side by side at small size, the Noto Sans JP and Zen Maru Gothic images (4) looked the same right away; the 2 BIZ UDPGothic images were hard to judge. Overlaid on the real font, the BIZ UDPGothic images differed only slightly at the edges.
- My line "5/6 or more means it works" was reached.
- Gemini app (1 request, Zen Maru Gothic Bold): IoU 0.92 with Zen Maru Gothic (Noto Sans JP 0.55, BIZ UDPGothic 0.40). Saved as JPEG.

## 4. Japanese text (2K)

Read by me (an AI) image by image, enlarging each character where needed.

| Text | Nano Banana 3: exact | Prediction | Nano Banana 2.1: exact | Prediction |
|---|---|---|---|---|
| Short: 本日休業 | 3/3 | 3/3 | 2/2 | 2/2 |
| Medium: 年末大感謝セール開催中 | 3/3 | 3/3 | 2/2 | 1/2 |
| Long: 十二月二十日（土）十時から駅前広場でもちつき大会 | 3/3 | 1/3 | 1/2 (one image wrote でももちつき, one extra も) | 0/2 |
| Hard kanji: 薔薇と檸檬の憂鬱な午後 | 2/3 (one image added 「」 around the title; every character was right) | 1/3 | 2/2 | 0/2 |
| Vertical: お品書き　天ぷら　蕎麦　鰻重 | 3/3 | 1/3 | 2/2 | 0/2 |
| Total | 14/15 (character error rate about 1%: the 2 added 「」) | 9/15 | 9/10 (about 1%: the 1 extra も) | 3/10 |

- Both versions did much better than I predicted. I had underrated the previous version.
- My line was "if Nano Banana 3 has a higher exact rate than 2.1 on 2 or fewer texts, 'better text' is not as good as claimed". It was higher only on the long text, so the line was hit. In these counts, Japanese text was already nearly right in 2.1, and I could not see an improvement in 3.
- Nano Banana 3 also decided things I did not ask for: brush-style lettering on the notices, and vertical writing for the 薔薇と檸檬 title in 2 of 3 images (2.1 also wrote that title vertically, in both of its 2 images).

## 5. Edit one object without touching the rest (1K)

Five generated scenes. The edit box and mask were decided after seeing each scene, before editing. "Far area" = more than 15% of the image size away from the box. The number is the share of far-area pixels whose color changed by more than 12 (out of 255) in any channel.

| Edit | (a) Words only: far area changed | (b) Mask: far area changed | Did the object change? (by eye) |
|---|---|---|---|
| Mug on a desk to red | 0.0% | 0.0% | Both turned red |
| Apples at a fruit stand to green apples | **8.6%** (mean difference over the whole image 4.3) | 0.0% | Both became green apples |
| Cushion on a sofa to yellow | **14.6%** (mean difference 6.1) | 0.0% | Both became mustard yellow |
| Write テスト on a blank chalkboard | 0.0% | 0.0% | Both wrote テスト |
| Remove a blue car from a street | 0.01% | 0.0% | Both removed it and left road |

| | Result | Prediction |
|---|---|---|
| (a) Far area under 0.5% | 3/5 | 1/5 |
| (a) Median far-area change | 0.01% | about 5% |
| (a) Whole image shifted (1 px or more) | 0/5 | 2/5 |
| (b) Far area under 0.1% | 5/5 | 5/5 |

- (a) My line "4/5 or more under 0.5% means words alone are enough" was not reached. The 2 failed images looked almost the same, but the whole picture had been redrawn with small changes.

### 5b. Repeating the words-only edit (API)

| Scene | Far area changed, 3 tries | Kept the rest |
|---|---|---|
| Sofa (cushion to yellow) | 14.6%, 0.0%, 14.7% | 1/3 |
| Fruit stand (apples to green apples) | 8.62%, 8.53%, 8.65% | 0/3 |
| Total | | 1/6 |

- The API did not redraw every time: each result either kept the rest or redrew the whole image, with no value in between. (My prediction for the 2 extra sofa tries was "both redrawn"; that was wrong. For the 2 extra fruit-stand tries it was "at least 1 redrawn"; that was right.)

### 5c. Gemini app (human tester, words only)

The app images came back at 2048 px as JPEG and were shrunk to 1024 px before measuring. For comparison, saving the original scene as a JPEG (quality 92) alone changed 0.22% of the far area.

| Try | Far area changed | Outside the box changed | Inside the box changed |
|---|---|---|---|
| Sofa, 1st | 0.01% | — | 53% |
| Sofa, 2nd | 0.01% | 0.01% | 52.9% |
| Sofa, 3rd | 0.01% | 0.02% | 53.0% |
| Fruit stand | 0.03% | 0.07% | 25.9% |

- The app kept the rest 4 times out of 4 (sofa 3/3, fruit stand 1/1); the API, 1 time out of 6 (sofa 1/3, fruit stand 0/3).
- Before the repeated runs (the extra fruit-stand API tries and the 2nd and 3rd app sofa tries), I wrote: "say the app is different only if, on the same scene, the app keeps the rest 3/3 and the API redraws 2 or more of 3". The sofa scene reached that line. The fruit stand had only 1 app try.
- The app wording was shorter than the API wording (app: クッションだけ黄色にして。ほかは変えないで。; API: 青いクッションの色だけを黄色に変えて。ほかは何も変えないで。; the fruit stand differs the same way). So the difference between app and API may come from the wording, and I do not say why it happened.

## 6. Split into layers (1K)

Three posters I built from earlier images (background scene + 2 transparent objects + a title), so the right answer is known, plus the generated sofa scene (no known answer).

| | Result | Prediction |
|---|---|---|
| Returned the requested 4 layers (background RGB + 3 RGBA) | 3/3 posters | 3/3 |
| Sofa scene, requested 3 layers | 3 | — |
| Object IoU 0.9 or more | 8/9 | 5/9 |
| Center shift within 10 px | 9/9 (largest 1.1 px) | 6/9 |
| Title text unchanged (by eye) | 3/3 | 2/3 |

| Poster | Object 1 IoU | Object 2 IoU | Title IoU |
|---|---|---|---|
| Classroom: plant, ring | 0.87 | 0.993 | 0.989 |
| Street: teacup, glass | 0.998 | 0.998 | 0.994 |
| Fruit stand: cat, ring | 0.997 | 0.993 | 0.989 |

- My line "8/9 or more with IoU 0.9 or more means layer splitting really works" was reached.
- Before running, I checked the measure itself: the right answer gives IoU 1.0 and shift 0; moving the plant 40 px gives IoU 0.45; scaling the ring by 1.2 gives 0.41.
- Added after seeing the results: stacking the returned layers again and comparing with the input, the share of pixels that changed by more than 12 in any channel was 6.4% (classroom), 8.8% (street), 13.3% (fruit stand) and 35.9% (sofa). The background layer was redrawn over the whole image, not only behind the removed objects (the red dots spread over the whole background in [images/08_layers_poster.jpg](images/08_layers_poster.jpg)). The filled-in area behind the objects differed from the true background by 10.1, 17.4 and 25.0 on average.
