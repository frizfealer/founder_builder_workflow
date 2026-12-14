-- Up Migration

-- Build step 3, slice 5: categories (use case 13; spec.md, "Build step 3, slice 5"). The twelve ready-made categories
-- are not stored: they are the same for every account, and lib/categories.ts lists them. A category a user creates
-- belongs to that account (AD-7). Its name is unique in the account in any case: `name_key` is the name as
-- lib/categories.ts folds it, so a name the user already has picks that category instead of making a second (point 3).
CREATE TABLE categories (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  account_id uuid NOT NULL REFERENCES accounts (id) ON DELETE CASCADE,
  name text NOT NULL CHECK (char_length(name) BETWEEN 1 AND 30),
  name_key text NOT NULL,
  UNIQUE (account_id, name_key)
);

-- The categories a habit is in, each either one of the twelve ready-made ones, by its name, or one the user created.
-- An archived habit keeps its categories; a deleted habit, or a deleted account, takes them with it.
CREATE TABLE habit_categories (
  habit_id uuid NOT NULL REFERENCES habits (id) ON DELETE CASCADE,
  ready_made text,
  category_id uuid REFERENCES categories (id) ON DELETE CASCADE,
  CHECK ((ready_made IS NULL) <> (category_id IS NULL)),
  UNIQUE (habit_id, ready_made),
  UNIQUE (habit_id, category_id)
);

-- Down Migration

DROP TABLE habit_categories;
DROP TABLE categories;
