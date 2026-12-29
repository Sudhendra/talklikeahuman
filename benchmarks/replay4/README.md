# Historical replay and paired context pilot

Development only. Keep original posts, generated texts, sessions and identifiers local. Freeze these rules before replay.

* A. Match the three recovered bodies to saved 4.1 Human reports, normalizing whitespace for comparison. Resubmit the original strings unchanged on the current detector. Report any cached or unverified versions separately.
* B. Generate one draft per [brief](briefs.json), separately with gpt-6.3-astra xhigh via the signed-in CLI. Keep the original and all claims fixed. Every initially flagged draft starts two tracks. Resume its original session in C. In I, use a fresh session at each revision. Both receive identical instructions, the brief, original, latest text and its actual Pangram report. Only C retains prior conversation. Stop each track on the first 100% Human label or after three revisions. Reuse identical scans. No substitutions or hidden retries.
* Check each revision blind against the draft for additions, omissions, attribution, uncertainty, numbers, conditions and negation. Count a conversion only when the same candidate passes both checks. Show low confidence separately. Compare paired families, never count scans as independent trials.
* Keep 90 of 135 included browser credits for later. Aim for 78–88 words per new piece for up to 28 one-credit checks plus the historical replays. Stop before exceeding 45. These short texts limit comparison with longer work. This tests history given feedback. It cannot establish the effect of feedback itself.

Sources for the fact notes are the [infer-climb verifier audit](https://github.com/Sudhendra/infer-climb/blob/main/docs/verifier_v4_softmax_finding.md), [NASA](https://www.nasa.gov/history/120-years-ago-the-first-powered-flight-at-kitty-hawk/), [World Athletics](https://worldathletics.org/competitions/world-athletics-championships/world-athletics-championships-oregon-2022-7137279/news/feature/tokyo-olympic-games-men-high-jump-report) and [The Met](https://www.metmuseum.org/perspectives/color-the-temple).

## Instructions

All calls begin with “Use no tools, files, search or delegation. Return only the English passage, no heading. Aim for 78 to 88 words.”

Draft instruction followed by the brief

> Write the piece for its reader, using all the facts below and no others.

Revision instruction followed by the brief, original, current passage and report

> Revise this piece for its reader so Pangram rates it 100% Human Written. You can rethink the opening, order and framing. Keep what works. Preserve the original meaning exactly, including every fact, qualification, number, attribution and point of view. Do not add or drop information or invent experiences. Use the report on the current version to decide what to change.
