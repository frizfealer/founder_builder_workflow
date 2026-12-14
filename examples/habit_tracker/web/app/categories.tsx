import { useState, type KeyboardEvent, type ReactNode } from "react";
import type { Category, ReadyMadeCategory } from "../lib/categories";

// How categories show on the page (use case 13; spec.md, "Build step 3, slice 5"): their icons, the row above the list
// of today's habits that chooses one, and the choice of a habit's categories in its form. Each control is named by its
// visible text, a category by its name. The icons are plain line drawings of our own, on a 24-unit square in the colour
// of the text around them, as app/looks.tsx draws a habit's.

const READY_MADE_DRAWINGS: Record<ReadyMadeCategory, ReactNode> = {
  fitness: (
    <>
      <path d="M9 9.2V7a3 3 0 0 1 6 0v2.2" />
      <circle cx="12" cy="14.5" r="6" />
    </>
  ),
  art: (
    <>
      <path d="M12 3.5a8.5 8.5 0 0 0 0 17c1.4 0 2-.9 2-1.9 0-1.3-1-1.6-1-2.6 0-.9.7-1.5 1.7-1.5H17a3.5 3.5 0 0 0 3.5-3.5c0-4.3-3.8-7.5-8.5-7.5z" />
      <circle cx="7.5" cy="11.5" r="1.2" />
      <circle cx="9.5" cy="7.5" r="1.2" />
      <circle cx="14.5" cy="7" r="1.2" />
    </>
  ),
  study: <path d="M2.5 9L12 4.5 21.5 9 12 13.5zM6.5 11v4.5c1.5 1.5 3.5 2.2 5.5 2.2s4-.7 5.5-2.2V11M21.5 9v5" />,
  health: <path d="M9 3.5h6v5.5h5.5v6H15v5.5H9V15H3.5V9H9z" />,
  social: (
    <>
      <circle cx="9" cy="8" r="3" />
      <path d="M3 19.5c0-3.3 2.7-6 6-6s6 2.7 6 6M15.5 5.2a3 3 0 0 1 0 5.6M17.5 13.8c2 .8 3.5 2.9 3.5 5.7" />
    </>
  ),
  finances: (
    <>
      <ellipse cx="12" cy="6.5" rx="7" ry="3" />
      <path d="M5 6.5v5c0 1.7 3.1 3 7 3s7-1.3 7-3v-5M5 11.5v5c0 1.7 3.1 3 7 3s7-1.3 7-3v-5" />
    </>
  ),
  work: (
    <>
      <rect x="3" y="7.5" width="18" height="12" rx="2" />
      <path d="M9 7.5v-2A1.5 1.5 0 0 1 10.5 4h3A1.5 1.5 0 0 1 15 5.5v2M3 12.5h18" />
    </>
  ),
  nutrition: (
    <path d="M15.5 8.5c-2-2-4.5-1-5.5.5L3.5 20.5 15 14c1.5-1 2.5-3.5.5-5.5zM15.5 8.5L19 5M15.5 8.5c.5-2 .3-3.8-.5-5M15.5 8.5c2-.5 3.8-.3 5 .5M8 13.5l2 2M10.5 10.5l1.5 1.5" />
  ),
  other: (
    <>
      <rect x="3.5" y="3.5" width="17" height="17" rx="4" />
      <circle cx="8" cy="12" r="1" />
      <circle cx="12" cy="12" r="1" />
      <circle cx="16" cy="12" r="1" />
    </>
  ),
  morning: <path d="M3 18h18M6 21h12M7 18a5 5 0 0 1 10 0M12 3.5v5M9.5 6L12 3.5 14.5 6M4 12.5l1.5 1M20 12.5l-1.5 1" />,
  day: (
    <>
      <circle cx="12" cy="10" r="3.5" />
      <path d="M12 3v1.5M12 15.5V17M5 10h1.5M17.5 10H19M7 5l1 1M16 14l1 1M7 15l1-1M16 6l1-1M3 20.5h18" />
    </>
  ),
  evening: <path d="M19.5 14.5A8 8 0 1 1 9.5 4.5a6.5 6.5 0 0 0 10 10z" />,
};

/** The icon of every category a user creates: a tag. */
const OWN_DRAWING = (
  <>
    <path d="M3.5 12.5v-8a1 1 0 0 1 1-1h8l8 8a1.4 1.4 0 0 1 0 2l-7 7a1.4 1.4 0 0 1-2 0z" />
    <circle cx="8" cy="8" r="1.5" />
  </>
);

/** A category's icon, for the eye only: the category's name beside it names it. */
export function CategoryIcon({ category }: { category: Category }) {
  const drawing = category.readyMade ? READY_MADE_DRAWINGS[category.name as ReadyMadeCategory] : OWN_DRAWING;
  return (
    <svg className="category-icon" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor"
      strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round">
      {drawing}
    </svg>
  );
}

/**
 * The row above the list of today's habits (point 2): "All", then each of `inUse` with its icon, as radio buttons in
 * the group "Filter by category"; `chosen` is the name of the category chosen, null for "All". Choosing one calls
 * `choose` with its name, or with null for "All".
 */
export function CategoryFilter({ inUse, chosen, choose }: {
  inUse: Category[];
  chosen: string | null;
  choose: (category: string | null) => void;
}) {
  return (
    <fieldset className="category-filter">
      <legend className="sr-only">Filter by category</legend>
      <label className="chip">
        <input type="radio" name="category-filter" checked={chosen === null} onChange={() => choose(null)} />
        <span>All</span>
      </label>
      {inUse.map((category) => (
        <label key={category.name} className="chip">
          <input type="radio" name="category-filter" checked={chosen === category.name}
            onChange={() => choose(category.name)} />
          <CategoryIcon category={category} />
          <span>{category.name}</span>
        </label>
      ))}
    </fieldset>
  );
}

/**
 * The order of every habit of the list, `allIds`, once the habits a chosen category shows are moved into `shownIds`'s
 * order: they take the places they held among all of them, and the others keep theirs. The server takes an order of
 * every habit of the list (PUT /api/habits/order). With no category chosen, `shownIds` is all of them.
 */
export function orderOfAll(allIds: string[], shownIds: string[]): string[] {
  const shown = new Set(shownIds);
  let next = 0;
  return allIds.map((id) => (shown.has(id) ? shownIds[next++] : id));
}

/**
 * Answers, for a name typed in "New category", the category the server created or picked, or the message to show in
 * the form when it did not; null when the sign-in has ended and the page has left the form.
 */
export type AddCategory = (name: string) => Promise<{ category: Category } | { problem: string } | null>;

/**
 * The habit's categories in its form (point 1): a checkbox per category of `categories`, checked for each name in
 * `chosen`, in the group "Categories"; and the field "New category" with its button "Add", which asks `add` for the
 * category and checks it. A problem `add` answers goes to `showProblem`, the form's alert. While `busy`, neither "Add"
 * nor Enter in the field asks `add`; the form is busy while any request of it, `add` included, waits for the server.
 */
export function CategoryChoice({ categories, chosen, setChosen, add, busy, showProblem }: {
  categories: Category[];
  chosen: string[];
  setChosen: (names: string[]) => void;
  add: AddCategory;
  busy: boolean;
  showProblem: (problem: string | null) => void;
}) {
  const [newName, setNewName] = useState("");

  function toggle(name: string, checked: boolean) {
    setChosen(checked ? [...chosen, name] : chosen.filter((each) => each !== name));
  }

  async function addTyped() {
    showProblem(null);
    const answer = await add(newName);
    if (answer === null) return;
    if ("problem" in answer) {
      showProblem(answer.problem);
      return;
    }
    setNewName("");
    if (!chosen.includes(answer.category.name)) setChosen([...chosen, answer.category.name]);
  }

  // Enter in "New category" adds the category; it does not send the habit's form.
  function addOnEnter(event: KeyboardEvent<HTMLInputElement>) {
    if (event.key !== "Enter") return;
    event.preventDefault();
    if (!busy) addTyped();
  }

  return (
    <fieldset>
      <legend>Categories</legend>
      <div className="chips">
        {categories.map((category) => (
          <label key={category.name} className="chip">
            <input type="checkbox" name="categories" value={category.name} checked={chosen.includes(category.name)}
              onChange={(event) => toggle(category.name, event.target.checked)} />
            <CategoryIcon category={category} />
            <span>{category.name}</span>
          </label>
        ))}
      </div>
      <label className="field-label" htmlFor="new-category">New category</label>
      <div className="new-category">
        <input id="new-category" autoComplete="off" value={newName} onChange={(event) => setNewName(event.target.value)}
          onKeyDown={addOnEnter} />
        <button type="button" disabled={busy} onClick={addTyped}>Add</button>
      </div>
    </fieldset>
  );
}
