-- Up Migration

-- Build step 4, slice 3: the habits the user chose to keep working while the account is on the free version with more
-- active habits than it allows, by their ids (rule 7); null until the user has chosen, and again once they pay. The ids
-- stay when a habit chosen is archived or deleted, so that the choice still counts as made (lib/habits.ts).
ALTER TABLE accounts ADD COLUMN chosen_habits uuid[];

-- Down Migration

ALTER TABLE accounts DROP COLUMN chosen_habits;
