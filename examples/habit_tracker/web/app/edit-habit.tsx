"use client";

import { HabitDialog, HabitForm, type CategoryChoices, type FormAction, type HabitAsked } from "./new-habit";

// The dialog "Edit habit" that the button "Edit" of a habit's row opens (use case 6; spec.md, "Build step 3, slice 4",
// point 1): the habit's name, colour, icon and categories, and no choice of how it is tracked; "Save", "Cancel", and
// "Archive".

/**
 * Shown while `habit` is given, starting from its name, colour, icon and categories. `save` and `archive` answer as a
 * FormAction does.
 */
export function EditHabitDialog({ habit, choices, save, archive, onClose }: {
  habit: HabitAsked | null;
  choices: CategoryChoices;
  save: (habit: HabitAsked) => Promise<string | null>;
  archive: FormAction;
  onClose: () => void;
}) {
  return (
    <HabitDialog open={habit !== null} titleId="edit-habit-title" onClose={onClose}>
      {habit && (
        <HabitForm title="Edit habit" titleId="edit-habit-title" start={habit} choices={choices} submitLabel="Save"
          submit={save} cancel={onClose} more={{ label: "Archive", act: archive }} />
      )}
    </HabitDialog>
  );
}
