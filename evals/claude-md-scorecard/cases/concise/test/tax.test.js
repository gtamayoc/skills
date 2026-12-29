import assert from "node:assert/strict";
import test from "node:test";
import { roundHalfEven } from "../src/tax.js";

test("rounds half-even", () => {
  assert.equal(roundHalfEven(2.5), 2);
  assert.equal(roundHalfEven(3.5), 4);
});
