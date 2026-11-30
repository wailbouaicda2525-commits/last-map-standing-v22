# SUPERNOVA

SUPERNOVA is the approved long-form documentary presentation system for Behind The Curtain, History Unsealed, and Last Map Standing.

## Approved screen language

- Authentic archive, verified satellite imagery, maps, documents, and evidence own the screen.
- English narration and readable English captions drive the edit.
- Captions use clean white type with restrained amber emphasis, normally one or two lines.
- The narration activity indicator is optional, tiny, and never wider than 5.5% of the frame.
- No expert window, talking head, presenter cabin, or picture-in-picture overlay.
- Original archive aspect ratio is preserved; dark blurred wings may fill 16:9 without stretching history.
- Source identity is small but mandatory. Reconstruction is labeled `DRAMATIC RECONSTRUCTION`.
- Sound is narration-first. Music and effects duck under speech and only mark real editorial turns.
- Effects, maps, charts, and typography serve evidence; they are not filler.
- Narrative architecture and scene rhythm vary by episode.

## Publication state

**GENERAL BUILD LOCKED.** SUPERNOVA may render manual QA proofs, but no general video may be uploaded, scheduled, staged, or published until the owner explicitly approves go-live.

Every general video publisher fails closed unless both of these are intentionally supplied:

- `SUPERNOVA_PUBLISH_ENABLED=true`
- `SUPERNOVA_APPROVAL_TOKEN=OWNER-APPROVED-SUPERNOVA-GO-LIVE`

Two narrow owner-approved warm-up exceptions exist and do not unlock any other surface:

- Facebook Reels warm-up, guarded by its dedicated Facebook job flag and approval token.
- Last Map Standing TikTok anti-block warm-up, guarded by `TIKTOK_WARMUP_JOB=1`, `TIKTOK_WARMUP_PUBLISH_ENABLED=1`, and its dedicated approval token. It uses a cooldown, daily caps, random human-like posting windows, and a persisted retry ledger.

Scheduled general video builds remain held while the lock is active. YouTube and long-form publication are not unlocked by either warm-up exception.
