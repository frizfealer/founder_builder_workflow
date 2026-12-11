/**
 * A setting the product takes from its environment and nowhere else: the secrets and addresses of the live product,
 * which web/render.yaml names and the owner enters in Render (AD-1, D9). Throws, naming the setting, when it is unset.
 */
export function fromEnvironment(name: string): string {
  const value = process.env[name];
  if (!value) throw new Error(`${name} is not set: the product takes it from its environment (render.yaml, DEPLOY.md)`);
  return value;
}
