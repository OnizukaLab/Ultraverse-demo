# Ultraverse Demo

English and Japanese narrated videos explaining **retroactive database repair** with Ultraverse, followed by recorded retail demonstrations.

**Paper:** [Ultraverse — ACM, DOI: 10.1145/3709734](https://dl.acm.org/doi/10.1145/3709734).

**Original implementation and tutorial:** [gogo9th/ultraverse-sigmod](https://github.com/gogo9th/ultraverse-sigmod). This repository contains the presentation, narration, recorded UI evidence, and video-generation code; the Ultraverse engine and interactive retail application are maintained in that upstream repository.

**Live demo:** [Open the interactive Ultraverse retail demo](http://winterstar.org:8080/).

## Watch

[Open the video player / 動画再生ページ](https://onizukalab.github.io/Ultraverse-demo/) — watch directly in your browser, with playback controls, captions, and chapter navigation.

| Language | Video | Narration | Captions |
| --- | --- | --- | --- |
| English | [▶ Watch in English](https://onizukalab.github.io/Ultraverse-demo/en.html) | [English transcript](storyboard/narration_en.md) | [English SRT](media/Ultraverse_Demo_EN.srt) |
| Japanese | [▶ 日本語版を再生](https://onizukalab.github.io/Ultraverse-demo/ja.html) | [Japanese transcript](storyboard/narration_ja.md) | [Japanese SRT](media/Ultraverse_Demo_JA.srt) |

Videos use 1920 × 1080 H.264 video, AAC narration, and an optional embedded subtitle track. The playback pages provide native browser controls and WebVTT captions. MP4 downloads are also available from each player. The English edition uses newly captured **English application screens**, English narration, diagrams, and captions. The Japanese edition retains its Japanese UI recording. Each edition reports measurements from its own capture session.

Duration: **3 minutes 57 seconds (English)** and **3 minutes 56 seconds (Japanese)**. Both editions keep the technical introduction and focus the demonstrations on operations and outcomes.

## What the introduction explains

1. **Why repair is needed after commit.** Ordinary transaction rollback cannot retroactively cancel a committed transaction. Conventional systems can still perform corrections and compensation. The challenge is repairing downstream business consequences, illustrated by a double-booked flight seat.
2. **Go back in the past → DB repair → go back to the future.** A three-stage branching timeline shows the original database universe and an alternative present constructed by modifying, inserting, or deleting a historical transaction and recomputing its consequences.
3. **Dependencies within a transaction.** Dynamic symbolic execution captures application data/control dependencies and supports a compact SQL-procedure representation that preserves effects on persistent database state, including decisions that change when inputs change.
4. **Dependencies between transactions.** Query analysis tracks potential database reads and writes at column and row granularity. It identifies unaffected work that can be omitted and mutually independent work that can run in parallel.
5. **Why the combination scales.** Symbolic execution alone does not automatically restrict replay across a long transaction history. Combining application semantics with database dependency analysis enables correct, selective, and parallel recomputation.

The conceptual diagrams explain the approach, rather than exposing the exact query graph of the recorded workload. Database time travel does not reverse external events such as notifications or payments; these require separate compensation.

## Recorded demonstrations

The **English UI was re-recorded on December 20, 2026**, with fresh runs of Scenario 1 and both Scenario 3 replay modes at the [live retail demo](http://winterstar.org:8080/). The Japanese video retains its **December 9, 2026** recording. These are individual demonstration runs, not the paper's benchmark evaluation.

The workload combines dunnhumby *The Complete Journey* shopping histories with Japanese e-Stat rice prices and modeled rice purchases. It covers 2,467 households and 225,613 post-checkpoint transactions. Purchase history is held fixed: this is business-logic/database recomputation, not a causal demand forecast.

- **Price correction (Scenario 1):** October 2024, Tokyo, 3,285 → 3,787 yen. English recording: 5.625 s replay (7.64 s through results; checkpoint load 46.80 s). Japanese recording: 10.352 s replay; 4,823 transactions (2.14%); 76 changed rows across six tables. The example shows spending crossing the membership threshold and affecting a subsequent coupon and payment.
- **Duplicate coupon removal (Scenario 3):** Compare selective replay with full replay using the same correction and checkpoint.

### Scenario 3: English recording (December 20, 2026)

| Timing boundary | Full replay | Ultraverse | Speedup |
| --- | ---: | ---: | ---: |
| Replay only | 254.608 s | 0.131 s | 1,943.6× |
| Replay start through result generation | 273.680 s | 0.890 s | 307.5× |
| Result generation plus checkpoint loading | 310.220 s | 41.180 s | 7.5× |

Full replay executed 225,612 transactions; Ultraverse executed 68. Checkpoint loading took 36.54 s and 40.29 s, respectively; the selective mode performs prepare-unique concurrently during loading. Each mode was run once. The four displayed changed rows matched exactly; whole-database equality was not independently verified. Initial database construction and pre-analysis are excluded. See [measurement record](evidence/measurements_en_20261220.json) and [English UI captures](captures/en_20261220/).

### Scenario 3: Japanese recording (December 9, 2026)

| Timing boundary | Full replay | Ultraverse | Speedup |
| --- | ---: | ---: | ---: |
| Replay only | 459.107 s | 0.174 s | 2,638.5× |
| Replay start through result generation | 483.78 s | 1.26 s | 384.0× |
| Result generation plus checkpoint loading | 533.63 s | 58.80 s | 9.1× |

Full replay executed 225,612 transactions; Ultraverse executed 68. Each mode was run once. Checkpoint loading took 49.85 s and 57.54 s, respectively. All rows in this table exclude pre-analysis and initial database construction. The four changed rows displayed by the application matched; this recording did **not** independently verify whole-database equality. These workload-specific measurements are distinct from the paper's benchmark results.

The videos assemble original screenshots and sequential UI captures. Waiting time and interaction gaps are shortened; this is not an uninterrupted real-time screen recording. Progress counters and result values in the source screenshots have not been changed.

## Benefits of Ultraverse for database repair

In real-world database applications, cancelling an erroneous historical transaction is often insufficient. Its effects on subsequent transactions must also be comprehensively identified so that appropriate compensation can be carried out.

| Application | Error or correction | Forward impact | Compensation targets | Evidence / official source |
| --- | --- | --- | --- | --- |
| **Medical insurance (Medicare Part D)** | Cancellation of a duplicate prescription claim | Accumulated out-of-pocket spending → later claims' cost-sharing → plan, manufacturer, and government settlement amounts | Additional charges, refunds, and revised settlements | [CMS: prescription drug event adjustments, deletions, and restacking][cms] |
| **Nursery admission allocation** | Incorrectly reported admission capacity | Admission selection → other applicants' placements → second-round vacancies | Additional offers, placement changes, and renewed notifications | [Toyohashi announcement: preserved PDF copy][toyohashi] |
| **Manufacturing** | Correction of historical raw-material purchase costs | Raw-material inventory valuation → manufactured-product costs → cost of goods sold and profit | Corrected inventory valuations and accounting entries | [ERPNext: Repost Item Valuation][erp-repost]; [Stock Value Comparison, §5: propagation to manufactured items and other warehouses][erp-propagation] |

These sources document actual needs for retroactive correction. CMS describes recalculation and restacking after retroactive claim changes, including updates to accumulated spending and beneficiary refunds. Toyohashi reported incorrect capacity at **8 of 66 facilities**, requiring **57 additional offers** and **32 moves to higher-preference facilities**, with renewed notifications. ERPNext documents retrospective stock valuation and accounting reposting, including propagation to manufactured items and transferred stock. The table summarizes candidate Ultraverse applications; it does **not** claim that these organizations use Ultraverse. The duplicate-claim and purchase-cost corrections are illustrative scenarios grounded in the documented repair mechanisms.

**Conventional approaches** require developers to anticipate propagation paths and implement compensation logic for each exceptional situation, creating a risk of overlooking unexpected consequences. Existing domain-specific repair mechanisms, such as those documented above, already address some cases.

**Ultraverse** analyzes transaction dependencies and uses **Rollback → Retroactive Action → Redo** to generate the database state that should have resulted. **Forward Impact Analysis** traces consequences from the corrected past to the present. Comparing the reconstructed state with the current state identifies the outcomes requiring compensation.

**Its essential benefit is identifying what must be compensated accurately and comprehensively within the recorded, replayable scope, without requiring developers to anticipate every propagation path for each error type.** Ultraverse thus provides a general foundation for supporting correct compensation, in addition to database repair. Real-world refunds, notifications, and other compensation still require separate execution and domain-specific decisions; completeness depends on which operations are recorded and can be replayed.

### Evidence URLs

Access checked on **December 20, 2026**: the CMS PDF was downloaded successfully (HTTP 200, valid PDF); both ERPNext pages were opened and their article bodies read in Chrome. Automated requests to ERPNext returned HTTP 403 in this environment, but browser access succeeded, so the official URLs are retained.

- **CMS — Reporting Requirements for Prescription Drug Event Adjustments and Deletions:** https://www.cms.gov/files/document/reporting-requirements-prescription-drug-event-adjustments-deletions-g-pdf.pdf
- **Toyohashi — December 25, 2024 announcement (PDF):** [Preserved PDF copy][toyohashi] · [Provenance and integrity](evidence/sources/README.md). This unchanged copy was retrieved from a January 22, 2025 archive capture. The [original city URL][toyohashi-original] is currently inaccessible, and the [external archive][toyohashi-archive] may return HTTP 429; use the preserved copy.
- **ERPNext — Repost Item Valuation:** https://docs.frappe.io/erpnext/repost-item-valuation
- **ERPNext — Stock Value Comparison:** https://docs.frappe.io/erpnext/stock-value-comparison

[cms]: https://www.cms.gov/files/document/reporting-requirements-prescription-drug-event-adjustments-deletions-g-pdf.pdf
[toyohashi]: https://onizukalab.github.io/Ultraverse-demo/evidence/sources/toyohashi_20241225_admission_correction.pdf
[toyohashi-archive]: https://web.archive.org/web/20250122083730id_/https://www.city.toyohashi.lg.jp/secure/113584/20241225_%E4%BF%9D%E8%82%B2%E5%9C%92%E7%AD%89%E3%81%AE%E4%BB%A4%E5%92%8C7%E5%B9%B44%E6%9C%88%E5%85%A5%E5%9C%92%E8%80%85%E3%81%AE%E4%B8%80%E6%AC%A1%E9%81%B8%E8%80%83%E3%81%AB%E3%81%8A%E3%81%91%E3%82%8B%E8%BF%BD%E5%8A%A0%E5%86%85%E5%AE%9A%E7%AD%89%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6.pdf
[toyohashi-original]: https://www.city.toyohashi.lg.jp/secure/113584/20241225_%E4%BF%9D%E8%82%B2%E5%9C%92%E7%AD%89%E3%81%AE%E4%BB%A4%E5%92%8C7%E5%B9%B44%E6%9C%88%E5%85%A5%E5%9C%92%E8%80%85%E3%81%AE%E4%B8%80%E6%AC%A1%E9%81%B8%E8%80%83%E3%81%AB%E3%81%8A%E3%81%91%E3%82%8B%E8%BF%BD%E5%8A%A0%E5%86%85%E5%AE%9A%E7%AD%89%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6.pdf
[erp-repost]: https://docs.frappe.io/erpnext/repost-item-valuation
[erp-propagation]: https://docs.frappe.io/erpnext/stock-value-comparison

## Rebuild or edit

Requirements: Python 3.10+, FFmpeg/ffprobe, Pillow, edge-tts, and Noto Sans CJK fonts. Speech synthesis requires access to the Microsoft Edge speech service; cached audio is reused when its text, voice, and rate are unchanged.

```bash
python -m pip install -r requirements.txt
python scripts/prepare_storyboard.py
python scripts/build.py --lang all
python scripts/validate.py
# Or: --lang ja / --lang en
# Inspect diagrams without generating audio/video:
python scripts/build.py --lang all --frames-only
```

- `scripts/prepare_storyboard.py`: bilingual narration and scene definitions.
- `scripts/shorten_storyboard.py`: shared 13-scene edit and concise narration for both 3–4 minute editions.
- `scripts/english_recording.py`: English UI capture mapping and narration generated from the December 20 measurements.
- `scripts/build.py`: diagrams, synthesized narration, timed subtitles, and video assembly.
- `storyboard/{ja,en}.json`: generated scene specifications; `voice` is the human-readable transcript and `tts` is pronunciation-controlled speech input.
- `captures/`: unchanged screenshots used in the recorded demonstration.
- `evidence/`: captured UI text and measurements.
- `media/`: final videos, SRT/WebVTT captions, and chapter timing JSON.
- `index.html`, `ja.html`, `en.html`, `player.css`, `player.js`: GitHub Pages playback site.
- `scripts/build_pages.py`: regenerate playback pages and WebVTT captions after editing videos (run after `scripts/build.py`).
- `build/`: temporary render and speech cache (ignored by Git).

Japanese speech explicitly uses **コメ** for rice, including **コメの価格登録**, while visible headings retain **米**. Voices: `ja-JP-NanamiNeural` and `en-US-AriaNeural`. Narration is synthesized. Font paths can be overridden with `ULTRAVERSE_FONT` and `ULTRAVERSE_FONT_BOLD`.

## Citation and acknowledgments

Please credit the original Ultraverse work and implementation when using this demo:

> Ronny Ko, Chuan Xiao, Makoto Onizuka, Zhiqiang Lin, and Yihe Huang. *Ultraverse: An Efficient What-if Analysis Framework for Software Applications Interacting with Database Systems.* Proceedings of the ACM on Management of Data, 3(1), 2025. [ACM / DOI: 10.1145/3709734](https://dl.acm.org/doi/10.1145/3709734). [arXiv version](https://arxiv.org/abs/2211.05327).

- **Implementation and interactive retail demo:** https://github.com/gogo9th/ultraverse-sigmod
- **Technical paper (version used to check this explanation):** https://arxiv.org/html/2211.05327v4
- **This video project:** https://github.com/OnizukaLab/Ultraverse-demo

Upstream software and third-party datasets retain their respective terms; this presentation repository does not relicense them.
