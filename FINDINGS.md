# Link Atlas findings

Across24 authored twelve-move traces, MiniLM kept the same top3 set across all seven declared thresholds for11 of48 episode/direction combinations. The numerical interval analysis also found11 stable combinations; it found no additional set change hidden between grid points. This is a threshold-sensitivity finding on our texts, not an estimate of human creativity or a reproduction of the original participant study.

| Saved outcome | MiniLM | Lexical TF-IDF comparison |
|---|---:|---:|
| Episode/direction combinations |48|48|
| Identical selected set across seven thresholds |11|20|
| Identical set across interval candidates |11|20|
| Grid-stable but interval-unstable |0|0|
| Guaranteed top3 move memberships across interval candidates |91|16|
| Reference-threshold combinations with a third/fourth boundary tie |0|48|
| Zero-score selected moves at reference threshold |0|128|
| Numerical interval candidate evaluations |4868|250|

Guaranteed memberships sum over48 combinations, maximum144; they are not91 distinct ideas. Lexical stability often comes from zero-score tie-breaking, so20/48 is not evidence of a better semantic model. Equal thresholds are not calibrated across representations. The seven-point grid captured all deterministic set variation found by the finer interval analysis in this suite. There is no demonstrated detection gain over that grid or an ordinary complete enumerator.

The24 episodes are eight authored scenes in base, exact-copy and author-intended paraphrase variants. Only move9 changes in each variant. Every text and threshold was fixed before model scoring. There are104 unique embedded texts and288 move instances. Exact copies are deduplicated before inference, then mapped back to positions. Artificial actor alternation is not interpreted as human/machine influence. Rank changes for the replaced move are saved in variant-comparison.json, with independent counting checks. We have no independently rated paraphrase equivalence or human critical-move labels.

The independent checker rebuilt6912 cosine entries with scalar math and checked every saved directional weight, rank, tie set, activation/crossing candidate and summary. First outputs were committed before an unchanged fresh collection. All five scientific output files are byte-identical between collections. All seven frozen inputs remain unchanged. The failed initial import and dependency-only repair remain in TECHNICAL_AMENDMENT.md; neither model nor study inputs were changed.

The application makes a review task explicit: inspect the move text and graph, compare the reference threshold to nearby choices, preserve a note, and export the exact decision context. Numerical stability does not certify that a move matters to a designer. A causal claim would require suitable human judgments and study design. The piecewise-linear scan uses floating-point cosines and tolerance1e-9; it is not a formally verified real-arithmetic certificate.

Original paper: Smith et al., Fuzzy Linkography: Automatic Graphical Summarization of Creative Activity Traces, C&C2025, arXiv2502.04599v2. Upstream pin4f6f4634dafb68dba60297e7c161c496a6407511 was read but is not redistributed. The paper's participant datasets, figures and source code are not bundled. No original user study, semantic-model improvement, creativity gain or advising availability is claimed.
