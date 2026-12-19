// Categories (use case 13; spec.md, "Build step 3, slice 5"; AD-7), through the HTTP API (AD-2) on this run's fresh
// database (AD-4), and the parts of the page that draw them, rendered as the browser gets them. Each test signs up users
// of its own, so it reads no other test's habits or categories.
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, test } from "vitest";
import { CategoryFilter, CategoryIcon, orderOfAll } from "../app/categories";
import { READY_MADE_CATEGORIES } from "../lib/categories";
import { newUser } from "./users";
import type { Visitor } from "./visitor";

const NOW = "2026-03-05T12:00:00Z";
const TWELVE = [
  "fitness", "art", "study", "health", "social", "finances", "work", "nutrition", "other", "morning", "day", "evening",
];

let emails = 0;

function userWith(habits: string[]): Promise<Visitor> {
  emails += 1;
  return newUser(`categories.${emails}`, NOW, habits);
}

async function idOf(user: Visitor, name: string): Promise<string> {
  return (await user.today()).habits.find((habit) => habit.name === name)!.id;
}

const createCategory = (user: Visitor, name: unknown) => user.call("POST", "/api/categories", { name });
const putIn = async (user: Visitor, habit: string, categories: unknown) =>
  user.call("PUT", `/api/habits/${await idOf(user, habit)}/categories`, { categories });

async function categoriesOf(user: Visitor, habit: string): Promise<string[]> {
  return (await user.today()).habits.find((each) => each.name === habit)!.categories;
}

async function ownCategories(user: Visitor): Promise<string[]> {
  return (await user.today()).categories.filter((category) => !category.readyMade).map((category) => category.name);
}

async function narrowedTo(user: Visitor, category: string) {
  return user.call("GET", `/api/today?category=${encodeURIComponent(category)}`);
}

const namesIn = (view: { habits: { name: string }[] }) => view.habits.map((habit) => habit.name);

describe("the ready-made list (use case 13)", () => {
  test("test_ready_made_list_holds_exactly_the_twelve_categories_in_order", async () => {
    const user = await userWith(["Read"]);

    const { categories } = await user.today();

    expect(categories).toEqual(TWELVE.map((name) => ({ name, readyMade: true })));
    expect(READY_MADE_CATEGORIES).toEqual(TWELVE);
  });

  test("test_each_ready_made_category_has_an_icon_of_our_own", () => {
    // Should draw each of the twelve, and a category a user creates, with a drawing no other category shares.
    const drawn = [...TWELVE.map((name) => ({ name, readyMade: true })), { name: "Languages", readyMade: false }]
      .map((category) => renderToStaticMarkup(createElement(CategoryIcon, { category })));

    for (const icon of drawn) {
      expect(icon).toMatch(/^<svg class="category-icon" viewBox="0 0 24 24" aria-hidden="true"[^>]*>.*<(path|circle|rect|ellipse) /);
    }
    expect(new Set(drawn).size).toBe(drawn.length);
  });
});

describe("putting a habit in categories (use case 13; spec.md, \"Build step 3, slice 5\", points 1 and 3)", () => {
  test("test_put_habit_in_a_ready_made_category", async () => {
    const user = await userWith(["Read"]);

    const answer = await putIn(user, "Read", ["study"]);

    expect(answer.status, JSON.stringify(answer.body)).toBe(200);
    expect(answer.body.habits[0].categories).toEqual(["study"]);
    expect(await categoriesOf(user, "Read")).toEqual(["study"]);
  });

  test("test_create_a_category_and_put_habit_in_it", async () => {
    const user = await userWith(["Read"]);

    const created = await createCategory(user, "Languages");
    const put = await putIn(user, "Read", ["Languages"]);

    expect(created.status, JSON.stringify(created.body)).toBe(201);
    expect(created.body.category).toEqual({ name: "Languages", readyMade: false });
    expect(created.body.categories.map((c: { name: string }) => c.name)).toEqual([...TWELVE, "Languages"]);
    expect(put.status, JSON.stringify(put.body)).toBe(200);
    expect(await categoriesOf(user, "Read")).toEqual(["Languages"]);
  });

  test("test_habit_can_be_in_several_categories_ready_made_and_own", async () => {
    // Should keep both, the ready-made first, each once however it was named, and replace them on the next change.
    const user = await userWith(["Read"]);
    await createCategory(user, "Languages");

    const both = await putIn(user, "Read", ["Languages", "evening", "LANGUAGES", "Evening"]);
    expect(both.status, JSON.stringify(both.body)).toBe(200);
    expect(await categoriesOf(user, "Read")).toEqual(["evening", "Languages"]);

    expect((await putIn(user, "Read", ["morning"])).status).toBe(200);
    expect(await categoriesOf(user, "Read")).toEqual(["morning"]);
    expect((await putIn(user, "Read", [])).status).toBe(200);
    expect(await categoriesOf(user, "Read")).toEqual([]);
  });

  test("test_create_habit_in_categories", async () => {
    // Should create a habit already in the categories named, and refuse, creating nothing, one naming no category.
    const user = await userWith([]);
    await createCategory(user, "Languages");

    const created = await user.call("POST", "/api/habits", {
      name: "Read", colour: "green", icon: "book", categories: ["study", "languages"],
    });
    const refused = await user.call("POST", "/api/habits", {
      name: "Cook", colour: "green", icon: "book", categories: ["Cooking"],
    });

    expect(created.status, JSON.stringify(created.body)).toBe(201);
    expect(created.body.habits[0]).toMatchObject({ name: "Read", categories: ["study", "Languages"] });
    expect(refused.status).toBe(400);
    expect(refused.body.error).toBe("no such category: Cooking");
    expect(namesIn(await user.today())).toEqual(["Read"]);
  });

  test("test_category_name_is_required_and_has_up_to_30_characters", async () => {
    const user = await userWith(["Read"]);

    const refused = [
      await createCategory(user, undefined),
      await createCategory(user, "   "),
      await createCategory(user, "a".repeat(31)),
    ];
    const longest = await createCategory(user, ` ${"😀".repeat(30)} `);

    expect(refused.map((answer) => answer.status)).toEqual([400, 400, 400]);
    expect(refused[0].body.error).toBe("a category's name is required");
    expect(refused[1].body.error).toBe("a category's name is required");
    expect(refused[2].body.error).toBe("a category's name has up to 30 characters");
    expect(longest.status, JSON.stringify(longest.body)).toBe(201);
    expect(await ownCategories(user)).toEqual(["😀".repeat(30)]);
  });

  test("test_a_name_the_user_already_has_in_any_case_picks_that_category", async () => {
    // Should pick "Languages" for "languages", and "study" for "STUDY", making no second category.
    const user = await userWith(["Read"]);
    await createCategory(user, "Languages");

    const again = await createCategory(user, "languages");
    const readyMade = await createCategory(user, "STUDY");

    expect(again.status).toBe(200);
    expect(again.body.category).toEqual({ name: "Languages", readyMade: false });
    expect(readyMade.status).toBe(200);
    expect(readyMade.body.category).toEqual({ name: "study", readyMade: true });
    expect(await ownCategories(user)).toEqual(["Languages"]);
  });

  test("test_names_that_differ_only_by_full_case_folding_or_unicode_form_pick_one_category", async () => {
    // "STRASSE" is "Straße" in upper case, which lower-casing alone does not undo; "Café" is "Café" written
    // with a combining accent; "Ϊ́" is "ΐ" in upper case, and upper-casing "ΐ" gives three code
    // points, which lower-case to the letter taken apart.
    const user = await userWith(["Read"]);
    await createCategory(user, "Straße");
    await createCategory(user, "Café");
    await createCategory(user, "ΐ");

    const upper = await createCategory(user, "STRASSE");
    const decomposed = await createCategory(user, "Café");
    const greekCapital = await createCategory(user, "Ϊ́");

    expect(upper.status, JSON.stringify(upper.body)).toBe(200);
    expect(upper.body.category).toEqual({ name: "Straße", readyMade: false });
    expect(decomposed.status, JSON.stringify(decomposed.body)).toBe(200);
    expect(decomposed.body.category).toEqual({ name: "Café", readyMade: false });
    expect(greekCapital.status, JSON.stringify(greekCapital.body)).toBe(200);
    expect(greekCapital.body.category).toEqual({ name: "ΐ", readyMade: false });
    // Sorted here, since where the database's collation puts a Greek letter among Latin ones is not this test's matter.
    expect((await ownCategories(user)).sort()).toEqual(["Café", "Straße", "ΐ"].sort());
  });

  test("test_two_creations_of_one_name_at_once_make_one_category", async () => {
    // Should store the name of the request answered 201, whichever of the two the server takes first.
    const user = await userWith(["Read"]);
    const sent = ["Languages", "LANGUAGES"];

    const answers = await Promise.all(sent.map((name) => createCategory(user, name)));

    expect(answers.map((answer) => answer.status).sort()).toEqual([200, 201]);
    const created = sent[answers.findIndex((answer) => answer.status === 201)];
    expect(await ownCategories(user)).toEqual([created]);
  });

  test("test_setting_categories_is_refused_for_no_such_category_habit_or_body_and_for_an_archived_habit", async () => {
    // Should change nothing when refused, and keep an archived habit's categories until it is restored.
    const user = await userWith(["Read"]);
    const read = await idOf(user, "Read");
    await putIn(user, "Read", ["study"]);

    const noCategory = await putIn(user, "Read", ["study", "Cooking"]);
    const noList = await user.call("PUT", `/api/habits/${read}/categories`, { categories: "study" });
    const noHabit = await user.call("PUT", "/api/habits/00000000-0000-4000-8000-0000000000ff/categories", {
      categories: ["study"],
    });
    expect((await user.call("POST", `/api/habits/${read}/archive`)).status).toBe(200);
    const archived = await user.call("PUT", `/api/habits/${read}/categories`, { categories: ["art"] });
    expect((await user.call("POST", `/api/habits/${read}/restore`)).status).toBe(200);

    expect(noCategory.status).toBe(400);
    expect(noCategory.body.error).toBe("no such category: Cooking");
    expect(noList.status).toBe(400);
    expect(noList.body.error).toBe("categories is a list of category names");
    expect(noHabit.status).toBe(404);
    expect(archived.status).toBe(409);
    expect(await categoriesOf(user, "Read")).toEqual(["study"]);
  });

  test("test_editing_a_habit_keeps_its_categories_and_the_edit_takes_no_categories", async () => {
    const user = await userWith(["Read"]);
    const read = await idOf(user, "Read");
    await putIn(user, "Read", ["study"]);

    const edited = await user.call("PUT", `/api/habits/${read}`, { name: "Read a book", colour: "blue", icon: "book" });
    const withCategories = await user.call("PUT", `/api/habits/${read}`, {
      name: "Read", colour: "blue", icon: "book", categories: ["art"],
    });

    expect(edited.status).toBe(200);
    expect(await categoriesOf(user, "Read a book")).toEqual(["study"]);
    expect(withCategories.status).toBe(400);
    expect(withCategories.body.error).toBe("only a habit's name, colour and icon can be changed");
  });
});

describe("a category belongs to its account only (AD-7)", () => {
  test("test_second_account_sees_none_of_the_first_ones_categories", async () => {
    // Should neither offer nor take the first user's "Languages" for the second, nor let it change the first's habit.
    const first = await userWith(["Read"]);
    await createCategory(first, "Languages");
    await putIn(first, "Read", ["Languages"]);
    const second = await userWith(["Walk"]);

    const offered = (await second.today()).categories.map((category) => category.name);
    const putInFirsts = await putIn(second, "Walk", ["Languages"]);
    const createdInFirsts = await second.call("POST", "/api/habits", {
      name: "Read", colour: "green", icon: "book", categories: ["Languages"],
    });
    const narrowed = await narrowedTo(second, "Languages");
    const onFirstsHabit = await second.call("PUT", `/api/habits/${await idOf(first, "Read")}/categories`, {
      categories: ["study"],
    });
    const ownOfSameName = await createCategory(second, "languages");

    expect(offered).toEqual(TWELVE);
    expect(putInFirsts.status).toBe(400);
    expect(createdInFirsts.status).toBe(400);
    expect(createdInFirsts.body.error).toBe("no such category: Languages");
    expect(namesIn(await second.today())).toEqual(["Walk"]);
    expect(narrowed.status).toBe(404);
    expect(onFirstsHabit.status).toBe(404);
    expect(ownOfSameName.status, "the second user's own category of that name is a new one").toBe(201);
    expect(await ownCategories(second)).toEqual(["languages"]);
    expect(await ownCategories(first)).toEqual(["Languages"]);
    expect(await categoriesOf(first, "Read")).toEqual(["Languages"]);
  });
});

describe("choosing a category in the list of today's habits (spec.md, \"Build step 3, slice 5\", points 2 and 4)", () => {
  test("test_choosing_a_category_shows_only_its_habits_and_all_shows_every_active_habit", async () => {
    // Should give only "Read" for "Languages", in any case, every active habit again without a category, and the
    // history view unnarrowed.
    const user = await userWith(["Read", "Walk", "Water"]);
    await createCategory(user, "Languages");
    await putIn(user, "Read", ["Languages"]);
    await putIn(user, "Walk", ["morning"]);
    await putIn(user, "Water", ["morning", "health"]);

    const languages = await narrowedTo(user, "Languages");
    const inAnyCase = await narrowedTo(user, "LANGUAGES");
    const morning = await narrowedTo(user, "morning");
    const unused = await narrowedTo(user, "study");
    const unknown = await narrowedTo(user, "Cooking");
    const all = await user.today();
    const history = await user.call("GET", "/api/history");

    expect(languages.status, JSON.stringify(languages.body)).toBe(200);
    expect(namesIn(languages.body)).toEqual(["Read"]);
    expect(namesIn(inAnyCase.body)).toEqual(["Read"]);
    expect(namesIn(morning.body)).toEqual(["Walk", "Water"]);
    expect(languages.body.categories).toEqual(all.categories);
    expect(namesIn(unused.body)).toEqual([]);
    expect(unknown.status).toBe(404);
    expect(namesIn(all)).toEqual(["Read", "Walk", "Water"]);
    expect(namesIn(history.body)).toEqual(["Read", "Walk", "Water"]);
  });

  test("test_an_archived_habit_is_not_shown_under_its_category_and_keeps_it", async () => {
    const user = await userWith(["Read", "Walk"]);
    await putIn(user, "Read", ["study"]);
    await putIn(user, "Walk", ["study"]);
    const read = await idOf(user, "Read");

    await user.call("POST", `/api/habits/${read}/archive`);
    const whileArchived = await narrowedTo(user, "study");
    await user.call("POST", `/api/habits/${read}/restore`);
    const restored = await narrowedTo(user, "study");

    expect(namesIn(whileArchived.body)).toEqual(["Walk"]);
    expect(namesIn(restored.body)).toEqual(["Read", "Walk"]);
  });

  test("test_row_above_the_list_offers_all_and_each_category_in_use_with_its_icon", () => {
    // Should offer "All" then the categories given, each a radio button named by its name, with the chosen one checked.
    const page = renderToStaticMarkup(createElement(CategoryFilter, {
      inUse: [{ name: "morning", readyMade: true }, { name: "Languages", readyMade: false }],
      chosen: "Languages",
      choose: () => {},
    }));

    expect(page).toMatch(/^<fieldset class="category-filter"><legend class="sr-only">Filter by category<\/legend>/);
    const choices = [...page.matchAll(/<label class="chip"><input type="radio" name="category-filter"( checked="")?\/>(<svg[^]*?<\/svg>)?<span>([^<]*)<\/span>/g)]
      .map(([, checked, icon, name]) => ({ name, checked: checked !== undefined, icon: icon !== undefined }));
    expect(choices).toEqual([
      { name: "All", checked: false, icon: false },
      { name: "morning", checked: false, icon: true },
      { name: "Languages", checked: true, icon: true },
    ]);
  });

  test("test_moving_a_habit_under_a_category_keeps_the_other_habits_in_place", () => {
    // Should move the shown habits among the places they hold, so the order the server is sent names every habit.
    expect(orderOfAll(["a", "b", "c", "d"], ["d", "b"])).toEqual(["a", "d", "c", "b"]);
    expect(orderOfAll(["a", "b", "c"], ["c", "a", "b"])).toEqual(["c", "a", "b"]);
  });
});
