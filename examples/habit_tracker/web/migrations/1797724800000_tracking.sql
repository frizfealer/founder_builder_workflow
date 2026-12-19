-- Up Migration

-- Build step 6: how a habit is tracked (spec.md, rules 5 to 5d). `tracking` is fixed when the habit is created. A day is
-- done when its day record's amount reaches `goal`, for every mode: a yes-or-no habit's goal is 1 and its done days hold
-- the amount 1. `unit` is set for a measure only, and `on_tap` for a count only; which numbers and units each mode takes
-- is checked by the server (lib/tracking.ts).
--
-- Every habit stored before this step, and every habit the version of the product before it stores while a deploy
-- is under way, takes the defaults: yes or no, with the goal 1, so each of its days reads as before.
ALTER TABLE habits
  ADD COLUMN tracking text NOT NULL DEFAULT 'yes-or-no' CHECK (tracking IN ('yes-or-no', 'count', 'measure')),
  ADD COLUMN goal numeric NOT NULL DEFAULT 1 CHECK (goal > 0),
  ADD COLUMN unit text CHECK (char_length(unit) BETWEEN 1 AND 20),
  ADD COLUMN on_tap text CHECK (on_tap IN ('add-one', 'enter-total'));

-- Down Migration

ALTER TABLE habits
  DROP COLUMN on_tap,
  DROP COLUMN unit,
  DROP COLUMN goal,
  DROP COLUMN tracking;
