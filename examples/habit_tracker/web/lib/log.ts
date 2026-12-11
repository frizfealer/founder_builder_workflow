/**
 * Writes one line to the server's log, which is Render's log live (architecture notes, R10): the time, then what
 * happened. The caller never puts an email address, a name or a link in `what`.
 */
export function log(what: string): void {
  console.log(`${new Date().toISOString()} ${what}`);
}
