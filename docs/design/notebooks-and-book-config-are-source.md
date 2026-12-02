---
gist: "Read when: separating code from prose, moving examples out of notebooks, or editing Jupyter Book configuration and table-of-contents metadata."
---

# Notebooks and book configuration are source

**Decision.** Runnable examples and explanatory prose stay together in notebooks rather than in a conventional library. Book configuration and table-of-contents metadata are maintained as source artifacts.

**Why.** Together they let a rendered educational edition be regenerated.

**Contradicted by.** Extracting examples into a library, or treating configuration as generated output.
