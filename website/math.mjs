export function weights(matrix, direction, t) {
  return matrix.map((row, i) =>
    row.reduce(
      (sum, c, j) =>
        sum +
        ((direction === "fore" ? j > i : j < i)
          ? Math.max(0, (c - t) / (1 - t))
          : 0),
      0,
    ),
  );
}
export function ranking(scores) {
  const order = scores
    .map((_, i) => i)
    .sort((a, b) => scores[b] - scores[a] || a - b);
  return {
    selected: order.slice(0, 3).sort((a, b) => a - b),
    order,
    guaranteed: scores
      .map((s, i) =>
        scores.filter((v, j) => j !== i && v >= s - 1e-9).length < 3 ? i : null,
      )
      .filter((i) => i !== null),
    possible: scores
      .map((s, i) =>
        scores.filter((v, j) => j !== i && v > s + 1e-9).length < 3 ? i : null,
      )
      .filter((i) => i !== null),
    zero: order.slice(0, 3).filter((i) => scores[i] <= 1e-9).length,
    boundaryTie: Math.abs(scores[order[2]] - scores[order[3]]) <= 1e-9,
  };
}
export function validateMatrix(raw) {
  const m = raw.matrix,
    labels = raw.labels;
  if (!Array.isArray(m) || m.length < 4 || m.length > 20)
    throw Error("Use a square matrix with 4–20 moves.");
  if (!m.every((r) => Array.isArray(r) && r.length === m.length))
    throw Error(
      "Each row must have the same number of values as there are rows.",
    );
  for (let i = 0; i < m.length; i++)
    for (let j = 0; j < m.length; j++) {
      if (
        typeof m[i][j] !== "number" ||
        !Number.isFinite(m[i][j]) ||
        Math.abs(m[i][j]) > 1
      )
        throw Error("Every value must be a finite number between −1 and 1.");
      if (Math.abs(m[i][j] - m[j][i]) > 1e-9)
        throw Error("The matrix must be symmetric.");
      if (i === j && Math.abs(m[i][j] - 1) > 1e-9)
        throw Error("Set each diagonal value to 1.");
    }
  if (
    labels !== undefined &&
    (!Array.isArray(labels) ||
      labels.length !== m.length ||
      !labels.every((x) => typeof x === "string" && x.length <= 200))
  )
    throw Error(
      "Provide one text label per move, each at most 200 characters.",
    );
  return { matrix: m, labels: labels || m.map((_, i) => `Move${i + 1}`) };
}
