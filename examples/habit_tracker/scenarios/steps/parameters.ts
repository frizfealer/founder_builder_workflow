import { defineParameterType } from 'playwright-bdd';
import {
  habitColours,
  habitIcons,
  priceText,
  type EditorChoice,
  type HabitColour,
  type HabitIcon,
  type OnTap,
  type Period,
} from './screens';

const WEEKDAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const MONTHS = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December',
];

/** A day as a sentence names it ("Monday 2 March 2026"), with its date as `YYYY-MM-DD`. */
export type Day = { text: string; iso: string };

const DAY = `(?:${WEEKDAYS.join('|')}) \\d{1,2} (?:${MONTHS.join('|')}) \\d{4}`;

function dayNamed(text: string): Day {
  const [weekday, date, month, year] = text.split(' ');
  const utc = new Date(Date.UTC(Number(year), MONTHS.indexOf(month), Number(date)));
  if (WEEKDAYS[utc.getUTCDay()] !== weekday) throw new Error(`${text}: that date is a ${WEEKDAYS[utc.getUTCDay()]}`);
  return { text, iso: utc.toISOString().slice(0, 10) };
}

defineParameterType({ name: 'day', regexp: new RegExp(DAY), transformer: dayNamed });

/**
 * Two or more days as a sentence lists them, as "Monday 2 March 2026, Tuesday 3 March 2026 and today": `days` are
 * the days named by date, in the sentence's order, and `today` is true when the list ends with today.
 */
export type DayList = { days: Day[]; today: boolean };

defineParameterType({
  name: 'days',
  regexp: new RegExp(`(?:${DAY}, )*${DAY} and (?:${DAY}|today)`),
  transformer: (words: string): DayList => {
    const named = words.split(/, | and /);
    const today = named.at(-1) === 'today';
    return { days: (today ? named.slice(0, -1) : named).map(dayNamed), today };
  },
});

/** The day whose date is `iso`, written `YYYY-MM-DD`. */
export function dayOf(iso: string): Day {
  const utc = new Date(`${iso}T00:00:00Z`);
  if (Number.isNaN(utc.getTime()) || utc.toISOString().slice(0, 10) !== iso) throw new Error(`${iso} is not a date`);
  const text = `${WEEKDAYS[utc.getUTCDay()]} ${utc.getUTCDate()} ${MONTHS[utc.getUTCMonth()]} ${utc.getUTCFullYear()}`;
  return { text, iso };
}

/** The day `count` days after `day`, or before it when `count` is negative. */
export function daysAfter(day: Day, count: number): Day {
  return dayOf(new Date(Date.parse(`${day.iso}T00:00:00Z`) + count * 86_400_000).toISOString().slice(0, 10));
}

/** The number of days from `from` to `to`, negative when `to` comes first. */
export function daysBetween(from: Day, to: Day): number {
  return Math.round((Date.parse(`${to.iso}T00:00:00Z`) - Date.parse(`${from.iso}T00:00:00Z`)) / 86_400_000);
}

/** The same date a year before `day`; for 29 February, 28 February of the year before (spec.md, rule 4). */
export function oneYearBefore(day: Day): Day {
  const [year, month, date] = day.iso.split('-');
  return dayOf(`${Number(year) - 1}-${month}-${month === '02' && date === '29' ? '28' : date}`);
}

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

/**
 * The price a sentence says the user pays at, as "monthly price, 3 US dollars a month" or "yearly price, 20 a year":
 * the period it pays for and the price as the screens show it. An amount with no currency is in US dollars (spec.md,
 * section (b), row "Price").
 */
export type Price = { period: Period; text: string };

defineParameterType({
  name: 'price',
  regexp: /monthly price, \d+ (?:US dollars )?a month|yearly price, \d+ (?:US dollars )?a year/,
  transformer: (words: string): Price => {
    const period = words.startsWith('monthly') ? 'month' : 'year';
    return { period, text: priceText(Number(/\d+/.exec(words)![0]), period) };
  },
});

const AMOUNT = String.raw`-?\d+(?:\.\d+)?`;

/** An amount, a total or a daily goal, kept as the sentence writes it, since a When types it so: "5.25". */
defineParameterType({
  name: 'amount',
  regexp: new RegExp(AMOUNT),
  transformer: (amount: string): string => amount,
});

/** An amount on a past day; `unit` is there when the sentence names one, as "6 km on Monday 2 March 2026" does. */
export type AmountOnDay = { amount: string; unit?: string; day: Day };

const AMOUNT_ON_DAY = `${AMOUNT}(?: [a-z]+)? on ${DAY}`;

/** Two or more amounts as a sentence lists them, as "5 on Monday 2 March 2026 and 8 on Tuesday 3 March 2026". */
defineParameterType({
  name: 'amountsOnDays',
  regexp: new RegExp(`(?:${AMOUNT_ON_DAY}, )*${AMOUNT_ON_DAY} and ${AMOUNT_ON_DAY}`),
  transformer: (words: string): AmountOnDay[] =>
    words.split(/, | and /).map((part) => {
      const [what, day] = part.split(' on ');
      const [amount, unit] = what.split(' ');
      return { amount, unit, day: dayNamed(day) };
    }),
});

defineParameterType({
  name: 'onTap',
  regexp: /"add one"|"enter total"/,
  transformer: (words: string): OnTap => (words === '"add one"' ? 'add-one' : 'enter-total'),
});

defineParameterType({
  name: 'editorChoice',
  regexp: /"minus one"|"return to 0"/,
  transformer: (words: string): EditorChoice => (words === '"minus one"' ? 'minusOne' : 'returnToZero'),
});

const COUNTS = ['one', 'two', 'three', 'four', 'five'];

defineParameterType({
  name: 'count',
  regexp: new RegExp(COUNTS.join('|')),
  transformer: (word: string): number => COUNTS.indexOf(word) + 1,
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
