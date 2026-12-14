/**
 * Print the Studio demo calls for ThemeCluster. Does not broadcast.
 *
 *   node deploy/demo.mjs
 *
 * The comments are a constructed fixture. They are not a real consultation.
 */
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = dirname(dirname(fileURLToPath(import.meta.url)));
const fixture = JSON.parse(readFileSync(join(root, "examples", "park-comments.json"), "utf8"));

const plan = {
  broadcast: false,
  constructor: {},
  fixture: "examples/park-comments.json",
  note: fixture.note,
  open_round: [fixture.round_id, fixture.topic, fixture.max_themes, fixture.agreement_bps, fixture.one_per_author],
  submit_comment: fixture.comments.map((c) => [fixture.round_id, c]),
  close_round: [fixture.round_id],
  synthesize: [fixture.round_id],
  views: ["config", `get_round ${fixture.round_id}`, `get_comments ${fixture.round_id}`, `get_synthesis ${fixture.round_id}`],
};

console.log(JSON.stringify(plan, null, 2));
