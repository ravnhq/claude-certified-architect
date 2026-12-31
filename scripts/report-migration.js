// Shared by the report reader and inline exam pages. A v2 task number may
// now mean a different skill. Only accept explicit mappings and never merge
// conflicting percentages. A fresh PDF can still be matched by section name.
function migrateScores(payload, legacyTasks, objectives) {
  const values = payload?.scores;
  if (!values || typeof values !== "object" || Array.isArray(values)) return null;
  const remap = payload.v === 2 && payload.examIdentity?.code !== "CCAR-F";
  const scores = {};
  for (const [id, score] of Object.entries(values)) {
    const target = remap ? legacyTasks?.[id] : id;
    if (typeof target !== "string" || !Object.hasOwn(objectives, target)) return null;
    if (!Number.isInteger(score) || score < 0 || score > 100) return null;
    if (Object.hasOwn(scores, target) && scores[target] !== score) return null;
    scores[target] = score;
  }
  return Object.keys(scores).length ? scores : null;
}
