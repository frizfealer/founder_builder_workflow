/**
 * A setting the product takes from its environment and nowhere else: the secrets and addresses of the live product,
 * which web/render.yaml names and the owner enters in Render (AD-1, D9). Throws, naming the setting, when it is unset.
 */
export function fromEnvironment(name: string): string {
  const value = process.env[name];
  if (!value) throw new Error(`${name} is not set: the product takes it from its environment (render.yaml, DEPLOY.md)`);
  return value;
}

/**
 * The product's own address. BETTER_AUTH_URL is set by a local run, and by a live service that answers at another address
 * than the one Render gives it (DEPLOY.md, step 8).
 */
export function productAddress(): string {
  return process.env.BETTER_AUTH_URL || fromEnvironment("RENDER_EXTERNAL_URL");
}
