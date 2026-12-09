// `npm run start:local`: the product on this machine, on a fresh database, with the movable clock on, until Ctrl-C,
// which stops it and throws the database away. The port is PORT, or 3000.
import { startProduct } from "./local-product.mjs";

const port = Number(process.env.PORT ?? 3000);

// Caught from the start, so a Ctrl-C while the product is starting still throws its database away: the Postgres
// server runs detached from this terminal and would outlive the default exit.
let product;
let stopRequested = false;
for (const signal of ["SIGINT", "SIGTERM"]) {
  process.on(signal, async () => {
    if (stopRequested) return;
    stopRequested = true;
    if (product) {
      await product.stop();
      process.exit(0);
    }
  });
}

try {
  product = await startProduct({ port });
} catch (error) {
  // startProduct has thrown its database away. A Ctrl-C during the build kills the build before this process's
  // handler has run, so let it run before telling that failure from the Ctrl-C.
  await new Promise((resolve) => setImmediate(resolve));
  if (stopRequested) process.exit(130);
  throw error;
}
if (stopRequested) {
  await product.stop();
  process.exit(0);
}
console.log(`The habit tracker is up at ${product.baseUrl} on a fresh database, with the movable clock on.`);
console.log("Ctrl-C stops it and throws the database away.");
