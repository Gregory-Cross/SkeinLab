# Owner decisions

One line per decision, newest last. The owner is Gregory Cross.

- **2026-12-15. Plan, then build.** Build a standalone SkeinLab prototype outside the Loom compiler. Loom's design rules out an early build of the SRE (DESIGN.md D:2259, decided), to keep compiler choices from being bent toward the SRE. That rule is set aside for this standalone prototype only, and Loom's compiler plan is unchanged.
- **2026-12-15. Home.** The prototype lives in this new public repository, under the MIT license.
- **2026-12-15. Order.** Track A (gluing algebras) comes first.
- **2026-12-15. Process.** Work at a weight between "light" and "minimal", as PLAN.md section 8 describes.
- **2026-12-15. SkeinLab's aim.** SkeinLab looks for fits to richer structures that reveal signals, such as a TSP instance fitted to a manifold. It does not look only for cheaper representations, and such a fit need not be cheaper or exact. Loom's design agrees (DESIGN.md D:32, D:367-368).
- **2026-12-15. A6 targets.** After a short literature check, the owner chose three A6 targets: exact Hamiltonian-cycle connection ranks for small k, maximal independent sets, and perfect codes (efficient dominating sets). They run in that order.
