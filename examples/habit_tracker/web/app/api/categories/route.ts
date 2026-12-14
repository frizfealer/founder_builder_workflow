import { withAccount } from "../../../lib/account";
import { categoryNameFrom, createCategory } from "../../../lib/habits";
import { jsonObject, refuse } from "../../../lib/http";

// POST /api/categories with { "name": "Languages" }: creates a category of the account's own (use case 13; spec.md,
// "Build step 3, slice 5", point 3). A name the account already has, or one of the twelve ready-made ones, in any case,
// picks that category instead. Answers { "category": <the category created or picked>, "categories": <every category,
// as GET /api/today gives them> }, with 201 when it was created and 200 when it was picked; 400 with why for a missing
// name or one longer than lib/categories.ts allows; 401 with no one signed in.
export async function POST(request: Request) {
  return withAccount(request, "/api/categories", async (account) => {
    const name = categoryNameFrom(await jsonObject(request));
    if (typeof name !== "string") return refuse(400, name.refused);
    const { category, created, categories } = await createCategory(account, name);
    return Response.json({ category, categories }, { status: created ? 201 : 200 });
  });
}
