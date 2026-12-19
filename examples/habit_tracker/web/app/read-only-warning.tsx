import { FREE_ACTIVE_HABITS } from "../lib/full-version";

/**
 * The warning that some habits are read-only, with the two ways out (rule 7). It shows no price: `pay` opens the offer,
 * which does (rule 8a). It says nothing of a payment that ended, since an account that never paid may see it too, when it
 * had more habits than the free version allows before that limit existed.
 */
export function ReadOnlyWarning({ pay, choose }: { pay: () => void; choose: () => void }) {
  return (
    <section className="warning" aria-labelledby="read-only-title">
      <h2 id="read-only-title">Some of your habits are read-only</h2>
      <p>
        Nothing was deleted. The free version allows {FREE_ACTIVE_HABITS} active habits, so your {FREE_ACTIVE_HABITS}{" "}
        oldest keep working. You can still see every day of the others, but not check them in or edit them.
      </p>
      <p>Pay for the full version and every habit works again, or choose which {FREE_ACTIVE_HABITS} keep working.</p>
      <div className="ways">
        <button type="button" className="primary" onClick={pay}>Pay for the full version</button>
        <button type="button" onClick={choose}>Choose {FREE_ACTIVE_HABITS} habits</button>
      </div>
    </section>
  );
}
