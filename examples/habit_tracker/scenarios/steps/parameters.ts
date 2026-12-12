import { defineParameterType } from 'playwright-bdd';
import { habitColours, habitIcons, type HabitColour, type HabitIcon } from './screens';

const WEEKDAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const MONTHS = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December',
];

/** A day as a sentence names it ("Monday 2 March 2026"), with its date as `YYYY-MM-DD`. */
export type Day = { text: string; iso: string };

defineParameterType({
  name: 'day',
  regexp: new RegExp(`(?:${WEEKDAYS.join('|')}) \\d{1,2} (?:${MONTHS.join('|')}) \\d{4}`),
  transformer: (text: string): Day => {
    const [weekday, date, month, year] = text.split(' ');
    const utc = new Date(Date.UTC(Number(year), MONTHS.indexOf(month), Number(date)));
    if (WEEKDAYS[utc.getUTCDay()] !== weekday) throw new Error(`${text}: that date is a ${WEEKDAYS[utc.getUTCDay()]}`);
    return { text, iso: utc.toISOString().slice(0, 10) };
  },
});

/** The IANA time zone of each city a sentence names (test-handover.md, "The fixed user"). */
const TIME_ZONE_OF: Record<string, string> = { Tokyo: 'Asia/Tokyo', 'New York': 'America/New_York' };

defineParameterType({
  name: 'city',
  regexp: new RegExp(Object.keys(TIME_ZONE_OF).join('|')),
  transformer: (city: string): string => TIME_ZONE_OF[city],
});

defineParameterType({
  name: 'time',
  regexp: /\d{2}:\d{2}/,
  transformer: (time: string): string => time,
});

defineParameterType({
  name: 'colour',
  regexp: new RegExp(Object.keys(habitColours).join('|')),
  transformer: (colour: string): HabitColour => colour as HabitColour,
});

/** An icon of our own as a sentence names it, "the icon of a book", given as its key in `habitIcons`. */
defineParameterType({
  name: 'icon',
  regexp: new RegExp(`the icon of an? (?:${Object.keys(habitIcons).join('|')})`),
  transformer: (words: string): HabitIcon => words.replace(/^the icon of an? /, '') as HabitIcon,
});

/** Two or more habits' names, as `"Read", "Walk" and "Water"`, in the sentence's order. */
defineParameterType({
  name: 'habits',
  regexp: /"[^"]+"(?:, "[^"]+")* and "[^"]+"/,
  transformer: (words: string): string[] => [...words.matchAll(/"([^"]+)"/g)].map((m) => m[1]),
});

defineParameterType({
  name: 'doneness',
  regexp: /not done|done/,
  transformer: (words: string): boolean => words === 'done',
});

/** The instant at which the clock in `zone` reads `time` on `day`. */
export function instantAt(zone: string, day: Day, time: string): Date {
  const asIfUtc = Date.parse(`${day.iso}T${time}:00Z`);
  const guess = asIfUtc - offsetMs(zone, asIfUtc);
  // Measured again at the guess, so a change of offset between the two instants (summer time) is taken into account.
  return new Date(asIfUtc - offsetMs(zone, guess));
}

function offsetMs(zone: string, at: number): number {
  const name = new Intl.DateTimeFormat('en-US', { timeZone: zone, timeZoneName: 'longOffset' })
    .formatToParts(new Date(at))
    .find((part) => part.type === 'timeZoneName')!.value;
  const match = /^GMT(?:([+-])(\d{2}):(\d{2}))?$/.exec(name);
  if (!match) throw new Error(`Cannot read the offset of ${zone} from "${name}"`);
  if (!match[1]) return 0;
  const minutes = Number(match[2]) * 60 + Number(match[3]);
  return (match[1] === '-' ? -minutes : minutes) * 60_000;
}
