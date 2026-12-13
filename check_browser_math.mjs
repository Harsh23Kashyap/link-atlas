import fs from "node:fs";
import assert from "node:assert/strict";
import { weights, ranking, validateMatrix } from "./website/math.mjs";
const index = JSON.parse(fs.readFileSync("website/data.json"));
let n = 0;
for (const row of index.cases) {
  const b = JSON.parse(fs.readFileSync("website/" + row.file));
  for (const model of ["minilm", "lexical"])
    for (const d of ["fore", "back"])
      for (const r of [
        ...b.evaluation[model][d].grid,
        ...b.evaluation[model][d].interval,
      ]) {
        const w = weights(b.matrices[model], d, r.threshold),
          rank = ranking(w);
        assert(w.every((x, i) => Math.abs(x - r.scores[i]) < 2e-12));
        for (const k of ["selected", "guaranteed", "possible"])
          assert.deepEqual(rank[k], r[k]);
        assert.equal(rank.zero, r.zero_selected);
        assert.equal(rank.boundaryTie, r.boundary_tie);
        n++;
      }
}
assert.throws(() => validateMatrix({ matrix: [] }));
assert.throws(() =>
  validateMatrix({
    matrix: [
      [1, 0],
      [0, 1],
    ],
  }),
);
assert.throws(() =>
  validateMatrix({ matrix: Array.from({ length: 4 }, () => [1, 1, 1, NaN]) }),
);
assert.throws(() =>
  validateMatrix({
    matrix: [
      [1, 0.1, 0.2, 0.3],
      [0.2, 1, 0.4, 0.5],
      [0.2, 0.4, 1, 0.6],
      [0.3, 0.5, 0.6, 1],
    ],
  }),
);
console.log(
  "Browser math matches",
  n,
  "saved grid/interval conditions; invalid inputs rejected",
);
