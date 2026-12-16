-- Up Migration

-- Build step 4, slice 1: when each habit was created, by the product's clock, and its place in the order its account's
-- habits were created in, 1 being the first. They are kept for a habit's age (rule 7), and the order as well as the
-- moment because the clock can stand still, or be moved back, in a local or test run, so created_at alone cannot tell
-- which of two habits is older.
-- Nothing changes either once the habit is stored (lib/habits.ts).
ALTER TABLE habits
  ADD COLUMN created_at timestamptz,
  ADD COLUMN creation_order integer;

-- For a habit stored before this step neither was kept, so both are the best the tables give:
--   the order is that of the list, last habit first, since a new habit has always taken the place before the first;
--   it is the true order unless the user has moved habits. The place of an archived habit counts, as it kept it;
--   the moment is the account's sign-up, the earliest the habit can have been made. The tracer's fixed user never
--   signed up, so its habit takes the moment of this migration. A day record tells nothing sure, since a day before
--   the habit was created can be marked (rule 4).
UPDATE habits h
   SET created_at = known.created_at, creation_order = known.creation_order
  FROM (SELECT stored.id,
               COALESCE(person."createdAt", now()) AS created_at,
               row_number() OVER (PARTITION BY stored.account_id ORDER BY stored.position DESC) AS creation_order
          FROM habits stored
          JOIN accounts a ON a.id = stored.account_id
          LEFT JOIN auth_users person ON person."id" = a.user_id) known
 WHERE known.id = h.id;

ALTER TABLE habits
  ALTER COLUMN created_at SET NOT NULL,
  ALTER COLUMN creation_order SET NOT NULL,
  ADD CONSTRAINT habits_one_per_creation_order UNIQUE (account_id, creation_order);

-- Down Migration

ALTER TABLE habits
  DROP CONSTRAINT habits_one_per_creation_order,
  DROP COLUMN creation_order,
  DROP COLUMN created_at;
