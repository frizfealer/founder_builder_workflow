-- Up Migration

-- Build step 3, slice 4: an archived habit (use case 6) is in the list of archived habits only, with its days kept. It
-- keeps its position, so that restoring it puts it back in the place it had in the list (spec.md, "Build step 3, slice
-- 4", point 3). Every habit stored before this step is active.
ALTER TABLE habits ADD COLUMN archived boolean NOT NULL DEFAULT false;

-- Down Migration

ALTER TABLE habits DROP COLUMN archived;
