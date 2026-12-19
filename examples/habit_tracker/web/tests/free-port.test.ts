// The port a test run starts the product on (tests/start-product.ts). Asked for any port, macOS can give out one another
// program uses. No test can make it do so at will, so here the test holds a port itself and only the giving out is
// played; whether the port is then refused is the system's own answer. The scenarios, a package of their own, check
// their copy of the function the same way (../scenarios/tests/free-port.spec.ts).
import { createServer, Server, type AddressInfo } from "node:net";
import { expect, test } from "vitest";
import { freePort } from "./start-product";

/** Listens on a port until closed, on the one address given or on all of them. */
function holdPort(host?: string): Promise<Server> {
  return new Promise((resolve, reject) => {
    const holder = createServer();
    holder.once("error", reject);
    holder.listen(0, host, () => resolve(holder));
  });
}

/** Runs `ask` with the system giving out `port` to the first server that asks for any port, and says if one did. */
async function givingOut<T>(port: number, ask: () => Promise<T>): Promise<{ answer: T; gaveOut: boolean }> {
  const { listen } = Server.prototype;
  let gaveOut = false;
  Server.prototype.listen = function (this: Server, ...args: unknown[]) {
    if (args[0] === 0 && !gaveOut) {
      gaveOut = true;
      this.address = () => ({ address: "::", family: "IPv6", port });
    }
    return Reflect.apply(listen, this, args);
  } as typeof listen;
  try {
    const answer = await ask();
    return { answer, gaveOut };
  } finally {
    Server.prototype.listen = listen;
  }
}

test.each([
  ["all addresses", undefined],
  ["127.0.0.1 alone", "127.0.0.1"],
])("test_free_port_passes_over_a_port_held_on %s", async (_where, host) => {
  const holder = await holdPort(host);
  try {
    const { port: held } = holder.address() as AddressInfo;
    const { answer, gaveOut } = await givingOut(held, freePort);
    expect(gaveOut).toBe(true);
    expect(answer).not.toBe(held);
  } finally {
    holder.close();
  }
});
