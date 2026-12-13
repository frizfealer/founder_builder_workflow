import { addDays, type Day } from "./days";

// A habit's streaks (use case 5), for a habit due every day, the only kind build step 3 has: a streak is a run of done
// days in a row. A done day counts whatever day the habit was created (spec.md, "Build step 3, slice 3", point 3).

/**
 * `current`: the run that ends today or yesterday, so a day not yet done today does not break it and a day not done
 * before today does (rule 3); 0 when neither today nor yesterday is done. `best`: the longest run (rule 13), never less
 * than `current`.
 */
export type Streaks = { current: number; best: number };

/** The streaks of a habit done on the days `done`, today being `today`; a day after today is not counted. */
export function streaksOf(done: ReadonlySet<Day>, today: Day): Streaks {
  let current = 0;
  for (let day = done.has(today) ? today : addDays(today, -1); done.has(day); day = addDays(day, -1)) current += 1;

  let best = 0;
  let run = 0;
  let previous: Day | null = null;
  for (const day of [...done].filter((day) => day <= today).sort()) {
    run = previous !== null && addDays(previous, 1) === day ? run + 1 : 1;
    best = Math.max(best, run);
    previous = day;
  }
  return { current, best };
}
