-- Up Migration

-- Build step 3, slice 1: a habit's colour, its icon and its place in the list of today's habits (use case 1; spec.md,
-- "Build step 3, slice 1"). The names a colour and an icon may take are checked by the server (lib/habit-looks.ts):
-- an icon is the name of one of our own, or the emoji itself. The list shows habits by position, lowest first; a new
-- habit takes the place before the first (lib/habits.ts).
ALTER TABLE habits
  ADD COLUMN colour text,
  ADD COLUMN icon text,
  ADD COLUMN position integer;

-- Every habit stored before this step was made without a choice of look: until now each account had only "Read". It
-- takes green and the book, and its account's habits keep the order the list showed them in. No habit and no day
-- record is removed or changed otherwise.
UPDATE habits h
   SET colour = 'green', icon = 'book', position = placed.place
  FROM (SELECT id, row_number() OVER (PARTITION BY account_id ORDER BY id) AS place FROM habits) placed
 WHERE placed.id = h.id;

ALTER TABLE habits
  ALTER COLUMN colour SET NOT NULL,
  ALTER COLUMN icon SET NOT NULL,
  ALTER COLUMN position SET NOT NULL;

-- One habit per place in an account's list. Checked at the end of a transaction, so that a later change of order can
-- move habits past each other.
ALTER TABLE habits ADD CONSTRAINT habits_one_per_place UNIQUE (account_id, position) DEFERRABLE INITIALLY DEFERRED;

-- Down Migration

ALTER TABLE habits DROP CONSTRAINT habits_one_per_place;
ALTER TABLE habits
  DROP COLUMN position,
  DROP COLUMN icon,
  DROP COLUMN colour;
