---
name: ai103-learning-ux
description: Design, implement, or browser-test AI-103 practice navigation, answer controls, accessibility, or feedback.
---

Design for a learner moving quickly through many questions. Reuse the fixed action bar. Keep Check/Continue, Skip, and navigation at stable coordinates when hints, longer explanations, and status labels appear.

- Support mouse and keyboard on the same controls. Keep focus visible, preserve text entry and native dialog behavior, and expose shortcuts in the interface. Keep separate visual and accessible states for selected, saved, skipped, and graded.
- Browser-test at desktop and narrow viewport sizes. Select with 1–4, grade with Enter, open a hint, skip with S, navigate forward and back, and reload a saved draft. Compare the action bar and primary button bounding rectangles before and after feedback.
- Check that the timer, countdown expiry, progress and archive screens explain their current state. On mobile, verify that fixed controls fit within the viewport and the page remains usable with longer question text.

Use [WCAG 2.2](https://www.w3.org/TR/WCAG22/) for keyboard operation, focus visibility, non-color cues, and unobscured focus.
