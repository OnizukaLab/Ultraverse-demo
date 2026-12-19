# Ultraverse Demo

English and Japanese narrated videos explaining **retroactive database repair** with Ultraverse, followed by recorded retail demonstrations.

**Paper:** [Ultraverse — ACM, DOI: 10.1145/3709734](https://dl.acm.org/doi/10.1145/3709734).

**Original implementation and tutorial:** [gogo9th/ultraverse-sigmod](https://github.com/gogo9th/ultraverse-sigmod). This repository contains the presentation, narration, recorded UI evidence, and video-generation code; the Ultraverse engine and interactive retail application are maintained in that upstream repository.

## Watch

[Open the video player / 動画再生ページ](https://onizukalab.github.io/Ultraverse-demo/) — watch directly in your browser, with playback controls, captions, and chapter navigation.

| Language | Video | Narration | Captions |
| --- | --- | --- | --- |
| English | [▶ Watch in English](https://onizukalab.github.io/Ultraverse-demo/en.html) | [English transcript](storyboard/narration_en.md) | [English SRT](media/Ultraverse_Demo_EN.srt) |
| Japanese | [▶ 日本語版を再生](https://onizukalab.github.io/Ultraverse-demo/ja.html) | [Japanese transcript](storyboard/narration_ja.md) | [Japanese SRT](media/Ultraverse_Demo_JA.srt) |

Videos use 1920 × 1080 H.264 video, AAC narration, and an optional embedded subtitle track. The playback pages provide native browser controls and WebVTT captions. MP4 downloads are also available from each player. The English edition has English narration, diagrams, headings, and explanatory overlays; recorded application screens retain the original Japanese UI. Both editions reuse the same recorded results.

Duration: approximately **8 minutes (English)** and **8 minutes 54 seconds (Japanese)**.

## What the introduction explains

1. **Why repair is needed after commit.** Ordinary transaction rollback cannot retroactively cancel a committed transaction. Conventional systems can still perform corrections and compensation. The challenge is repairing downstream business consequences, illustrated by a double-booked flight seat.
2. **Go back in the past → DB repair → go back to the future.** A three-stage branching timeline shows the original database universe and an alternative present constructed by modifying, inserting, or deleting a historical transaction and recomputing its consequences.
3. **Dependencies within a transaction.** Dynamic symbolic execution captures application data/control dependencies and supports a compact SQL-procedure representation that preserves effects on persistent database state, including decisions that change when inputs change.
4. **Dependencies between transactions.** Query analysis tracks potential database reads and writes at column and row granularity. It identifies unaffected work that can be omitted and mutually independent work that can run in parallel.
5. **Why the combination scales.** Symbolic execution alone does not automatically restrict replay across a long transaction history. Combining application semantics with database dependency analysis enables correct, selective, and parallel recomputation.

The conceptual diagrams explain the approach, rather than exposing the exact query graph of the recorded workload. Database time travel does not reverse external events such as notifications or payments; these require separate compensation.

## Recorded demonstrations

The UI evidence was captured on **December 9, 2026**, at the retail demonstration deployed at `http://winterstar.org:8080/`. This revision was prepared on **December 20, 2026**. The new videos do not claim a fresh benchmark run.

The workload combines dunnhumby *The Complete Journey* shopping histories with Japanese e-Stat rice prices and modeled rice purchases. It covers 2,467 households and 225,613 post-checkpoint transactions. Purchase history is held fixed: this is business-logic/database recomputation, not a causal demand forecast.

- **Price correction (Scenario 1):** October 2024, Tokyo, 3,285 → 3,787 yen. Recorded replay: 10.352 s; 4,823 transactions (2.14%); 76 changed rows across six tables. The example shows spending crossing the membership threshold and affecting a subsequent coupon and payment.
- **Duplicate coupon removal (Scenario 3):** Compare selective replay with full replay using the same correction and checkpoint.

### Scenario 3: measured timing boundaries

| Timing boundary | Full replay | Ultraverse | Speedup |
| --- | ---: | ---: | ---: |
| Replay only | 459.107 s | 0.174 s | 2,638.5× |
| Replay start through result generation | 483.78 s | 1.26 s | 384.0× |
| Result generation plus checkpoint loading | 533.63 s | 58.80 s | 9.1× |

Full replay executed 225,612 transactions; Ultraverse executed 68. Each mode was run once. Checkpoint loading took 49.85 s and 57.54 s, respectively. All rows in this table exclude pre-analysis and initial database construction. The four changed rows displayed by the application matched; this recording did **not** independently verify whole-database equality. These workload-specific measurements are distinct from the paper's benchmark results.

The videos assemble original screenshots and sequential UI captures. Waiting time and interaction gaps are shortened; this is not an uninterrupted real-time screen recording. Progress counters and result values in the source screenshots have not been changed.

## Promising applications beyond retail

**Undoing an erroneous transaction alone may leave later database results inconsistent or business outcomes unfair.** Ultraverse reconstructs an alternative present by repairing the past and recomputing dependent business operations. Its combination of within-transaction symbolic execution and cross-transaction read/write dependency analysis provides a general approach to deriving the repaired DB state, reducing the need to handcraft propagation logic for every error type.

The following are **candidate applications, not implemented Ultraverse deployments**. The sources establish the underlying repair needs; the impact paths summarize proposed demo scenarios.

| Application | Real-world motivation | Potential forward impact |
| --- | --- | --- |
| **Nursery admission allocation** | Toyohashi's December 25, 2024 announcement reported understated capacity at **8 of 66 facilities**, requiring **57 additional offers** and **32 moves to higher-preference facilities**. [City announcement][toyohashi] | Correct capacity → rerun selection → update remaining places → revise other applicants' allocations → revise second-round vacancies. |
| **Duplicate prescription claims (Medicare Part D)** | Reversing a duplicate claim can change annual accumulated out-of-pocket spending and later benefit calculations. CMS requires affected prescription drug events to be recalculated and **restacked** after retroactive changes. [CMS guidance][cms] | Reverse duplicate → update cumulative spending → recompute later valid claims' cost-sharing → update manufacturer discounts and plan/government settlement data. |
| **Manufacturing purchase-cost corrections** | ERPNext already implements retrospective stock valuation and accounting reposting; its documentation notes propagation to manufactured items and stock transferred to other warehouses. [Reposting][erp-repost] · [Propagation][erp-propagation] | Correct purchase cost → raw-material valuation → finished-product cost → transferred inventory valuation → cost of goods sold → accounting entries. |

A common repair workflow is: **identify the erroneous transaction → Forward Impact Analysis → Rollback & Retroactive Action & Redo → compare the reconstructed and current DB states to identify required compensation**. This requires recorded transactions and replayable business logic. The state difference informs compensation; it does not by itself define every business action.

Nursery allocation is a particularly promising next demo because a capacity correction can affect third parties and allocation fairness, similarly to university laboratory assignment. Existing domain-specific repair tools can already handle some cases, as ERPNext illustrates. Ultraverse's proposed value is a reusable way to derive the corrected state across applications. **Already-issued admission notices, completed payments, and other external effects still require separate, domain-specific compensation.**

[toyohashi]: https://www.city.toyohashi.lg.jp/secure/113584/20241225_%E4%BF%9D%E8%82%B2%E5%9C%92%E7%AD%89%E3%81%AE%E4%BB%A4%E5%92%8C7%E5%B9%B44%E6%9C%88%E5%85%A5%E5%9C%92%E8%80%85%E3%81%AE%E4%B8%80%E6%AC%A1%E9%81%B8%E8%80%83%E3%81%AB%E3%81%8A%E3%81%91%E3%82%8B%E8%BF%BD%E5%8A%A0%E5%86%85%E5%AE%9A%E7%AD%89%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6.pdf
[cms]: https://www.cms.gov/files/document/reporting-requirements-prescription-drug-event-adjustments-deletions-g-pdf.pdf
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
