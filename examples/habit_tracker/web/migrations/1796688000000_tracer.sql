-- Up Migration

-- Every stored row belongs to an account (architecture notes, AD-7). Its time zone sets when its day ends
-- (decisions.md, rule 1).
CREATE TABLE accounts (
  id uuid PRIMARY KEY,
  time_zone text NOT NULL
);

-- The id is a habit's hidden id, made with the habit and unique across all accounts (rule 11).
CREATE TABLE habits (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  account_id uuid NOT NULL REFERENCES accounts (id) ON DELETE CASCADE,
  name text NOT NULL CHECK (char_length(name) BETWEEN 1 AND 50)
);

-- One record per habit per day, holding an amount (rule 5, AD-6). A day with no record is not done; a yes-or-no
-- habit stores 1.
CREATE TABLE day_records (
  habit_id uuid NOT NULL REFERENCES habits (id) ON DELETE CASCADE,
  day date NOT NULL,
  amount numeric NOT NULL CHECK (amount > 0),
  PRIMARY KEY (habit_id, day)
);

-- The tracer's one fixed user, whose time zone is America/New_York, and its one habit (AD-7). lib/account.ts names
-- this id; the sign-in slice replaces both.
INSERT INTO accounts (id, time_zone) VALUES ('00000000-0000-4000-8000-000000000001', 'America/New_York');
INSERT INTO habits (account_id, name) VALUES ('00000000-0000-4000-8000-000000000001', 'Read');

-- Down Migration

DROP TABLE day_records;
DROP TABLE habits;
DROP TABLE accounts;
