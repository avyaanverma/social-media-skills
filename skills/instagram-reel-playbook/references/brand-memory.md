---
name: brand-post-memory
description: Archive prior Instagram posts and carousels as a source-linked local design library. Capture exact copy and type metadata, identify recurring labels and layout combinations, then compare new drafts against established brand examples.
---

Work inside the user's chosen brand folder, defaulting to brand-library in the current project. Keep data separate for each brand. Read the existing index, approved rules and corrections before starting. Never rely on chat recall for exact text or font names.

## Capture the originals

- Inventory all source files and carousel pages in order. Preserve the originals, plus local filenames or links, checksums, page numbers, dimensions, language and publication dates if known. Prefer editable files or text-preserving PDF exports. Use public links or supplied files when the user specifies no accounts.
- For PDFs run python3 scripts/pdf_inventory.py path/to/file.pdf from this skill directory using Python with pdfplumber. Save the returned JSON under sources/<digest>/inventory.json. It records each glyph, its PDF font name, reported size, colour and coordinates. The included text is a reading-order estimate. A subset font name identifies the embedded face, not its licence, available file or original design-tool size. Check outlines, transformed text, ligatures, hidden OCR layers, logos and embedded images visually. If pdfplumber is unavailable, use an available PDF inspector and state any loss of detail.
- For editable designs retain original runs, line breaks, paragraph styles, text transformations, links, font family, weight, axes, size and units, tracking, leading, alignment, opacity, fills and geometry wherever exposed. For flattened artwork transcribe visually and compare twice at full size. Keep unknown fonts null. Record visual matches as estimates with rationale. Never describe a guessed font as confirmed.
- Save a UTF-8 transcript and structured per-slide records under sources/<digest>/. Record every visible text block including tiny labels, repeated logos, captions, legal copy, prices, slide counters and CTAs. Use a stable block ID, exact text, role, bounds, style, verification status, and source/page for each. Preserve raw extraction separately from corrected transcription. Flag gaps and contradictory sources.

## Identify combinations

Keep index.json for source IDs and page order. In patterns.json group observed combinations by post family, then slide role. Record co-occurring label, headline and body styles, palette, margins, baseline, image crop, gaze, negative space, product position, logo, swipe cue and next-slide transition. Include frequency, denominator, example pages and exceptions. A campaign-specific label is local to that series. A one-off example can guide a draft without becoming a global rule.

In approved.json preserve explicit brand choices, source references, version and exceptions. Distinguish the user's decisions from recurring observations. Keep corrections with the source they supersede and preserve older versions. Reprocessing the same digest should reuse existing reviewed work. Store approved originals and generated drafts separately.

## Apply and verify

For a new idea, select the closest existing post family and cite the example slide for each layout. Save new copy separately. Compare final render against source examples at mobile and full size. Check line breaks, punctuation, diacritics, glyph support, logo geometry, contrast, clipping and photographic treatment. Report confirmed matches, estimates and missing assets. When no prior posts are supplied, ask for representative designs and offer a clearly labelled new concept if useful.
