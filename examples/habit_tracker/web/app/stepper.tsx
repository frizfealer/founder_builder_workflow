// A number the user types, between a minus and a plus button (reference-flows.md, "The amount editor" and "The habit
// form"): the amount of the amount editor, and the daily goal of the habit's form. What is typed stays as typed, since
// the server judges it (AD-2); the buttons only write another number in the field.

/** The number typed, or 0 for a text that is none. */
export function typedNumber(text: string): number {
  const number = Number(text);
  return Number.isFinite(number) ? number : 0;
}

/**
 * The text of the number typed, `by` more, and not stepped down below `least`: a number above 0 that is already under it
 * stays, and 0, or a text that is no number, gives `least`.
 */
export function stepped(text: string, by: number, least: number): string {
  const number = typedNumber(text);
  // Rounded to the two decimals an amount may have: 8.2 - 1 is 7.2, not 7.199999999999999.
  const next = Math.round((number + by) * 100) / 100;
  if (next >= least) return String(next);
  return String(number > 0 ? Math.min(number, least) : least);
}

/**
 * The field whose id is `id`, with a button on each side that takes one off and adds one, named `minusLabel` and
 * `plusLabel`. `first` gives the field the focus when the dialog holding it opens, its text selected, so that typing
 * replaces it. `describedBy` is the id of what more is said of the field, or several, with spaces between.
 */
export function Stepper({ id, text, setText, least, minusLabel, plusLabel, describedBy, first = false }: {
  id: string;
  text: string;
  setText: (text: string) => void;
  least: number;
  minusLabel: string;
  plusLabel: string;
  describedBy: string;
  first?: boolean;
}) {
  return (
    <div className="stepper">
      <button type="button" aria-label={minusLabel} title={minusLabel} onClick={() => setText(stepped(text, -1, least))}>
        <span aria-hidden="true">−</span>
      </button>
      {/* showModal() looks for the attribute itself, which React's autoFocus does not write. */}
      <input id={id} inputMode="decimal" autoComplete="off" value={text} aria-describedby={describedBy}
        ref={first ? (field) => field?.setAttribute("autofocus", "") : undefined}
        onFocus={first ? (event) => event.currentTarget.select() : undefined}
        onChange={(event) => setText(event.target.value)} />
      <button type="button" aria-label={plusLabel} title={plusLabel} onClick={() => setText(stepped(text, 1, least))}>
        <span aria-hidden="true">+</span>
      </button>
    </div>
  );
}
