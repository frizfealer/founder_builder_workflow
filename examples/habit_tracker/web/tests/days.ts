export function daysFrom(first: string, last: string): string[] {
  const days = [];
  const end = new Date(`${last}T00:00:00Z`);
  for (let day = new Date(`${first}T00:00:00Z`); day <= end; day.setUTCDate(day.getUTCDate() + 1)) {
    days.push(day.toISOString().slice(0, 10));
  }
  return days;
}
