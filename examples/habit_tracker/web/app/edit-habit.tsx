"use client";

import { HabitDialog, HabitForm, type FormAction, type HabitAsked } from "./new-habit";

// The dialog "Edit habit" that the button "Edit" of a habit's row opens (use case 6; spec.md, "Build step 3, slice 4",
// point 1): the habit's name, colour and icon, and no choice of how it is tracked, since that is fixed when the habit is
// created (rule 5c); "Save", "Cancel", and "Archive".

/**
 * Shown while `habit` is given, starting from its name, colour and icon. `save` and `archive` answer as a FormAction
 * does.
 */
export function EditHabitDialog({ habit, save, archive, onClose }: {
  habit: HabitAsked | null;
  save: (habit: HabitAsked) => Promise<string | null>;
  archive: FormAction;
  onClose: () => void;
}) {
  return (
    <HabitDialog open={habit !== null} titleId="edit-habit-title" onClose={onClose}>
      {habit && (
        <HabitForm title="Edit habit" titleId="edit-habit-title" start={habit} submitLabel="Save" submit={save}
          cancel={onClose} more={{ label: "Archive", act: archive }} />
      )}
    </HabitDialog>
  );
}
