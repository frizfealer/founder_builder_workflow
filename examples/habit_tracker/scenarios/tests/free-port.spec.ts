// The port a scenario's product starts on (steps/product.ts). Asked for any port, macOS can give out one another program
// uses. No test can make it do so at will, so here the test holds a port itself and only the giving out is played;
// whether the port is then refused is the system's own answer. The product's own tests check their copy of the function
// the same way (../web/tests/free-port.test.ts).
import { createServer, Server, type AddressInfo } from 'node:net';
import { expect, test } from '@playwright/test';
import { freePort } from '../steps/product';

/** Listens on a port until closed, on the one address given or on all of them. */
function holdPort(host?: string): Promise<Server> {
  return new Promise((resolve, reject) => {
    const holder = createServer();
    holder.once('error', reject);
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
      this.address = () => ({ address: '::', family: 'IPv6', port });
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

for (const [where, host] of [
  ['all addresses', undefined],
  ['127.0.0.1 alone', '127.0.0.1'],
] as const) {
  test(`freePort passes over a port held on ${where}`, async () => {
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
}
