RECHECK: COMMAND

**Command:**

test "$(sed -n 's/^tools: //p' .claude/agents/manager-deployer.md | tr ',' '\n' | grep -o 'mcp__.*' | sort | tr '\n' ' ')" = "mcp__plugin_render_render__get_deploy mcp__plugin_render_render__get_service mcp__plugin_render_render__list_deploys mcp__plugin_render_render__list_logs mcp__plugin_render_render__list_services mcp__plugin_render_render__trigger_deploy " && sed -n '2,/^---$/p' .claude/agents/manager-builder.md | grep -q '^tools: ' && ! sed -n '2,/^---$/p' .claude/agents/manager-builder.md | grep -q 'mcp__'

I had no shell in this recheck, so I checked the command by reading and did not run it.

**Why:**
- The fault is in the second half of the old command, `! grep -q 'mcp__' .claude/agents/manager-builder.md`. It searches the whole file, and it now matches a sentence of the body that forbids the tools: `.claude/agents/manager-builder.md:80-82`, "never start it, and never call a tool of Render's (a name that starts `mcp__plugin_render_render__`)". That sentence gives the builder no tool.
- The builder's tools line holds none of Render's tools. `.claude/agents/manager-builder.md:6` is `tools: Read, Edit, Write, Grep, Glob, Bash, Skill, Agent`. The only `mcp__` in the file is on line 82.
- The deploy builder's line is right. `.claude/agents/manager-deployer.md:6` holds Read, Edit, Write, Grep, Glob, Bash and exactly the six named Render tools. The first half of the command matches this line and is unchanged.
- The tests that line (2) asks for are there and look only at the tools line: `.claude/skills/manage/tests/test_deploy.py:29` (exactly the six) and `:33-34` (no `mcp__` tool for builder, reviewer or advisor), through `tools()` at `.claude/skills/manage/tests/test_helpers.py:15-20`. The manage test suite is recorded with exit 0 on 3fc4e4db (`build/rc-275-2.txt:3-4`).

**What the corrected command reads in manager-builder.md:** lines 2 to 10, the frontmatter up to its closing `---`. This is where an agent definition grants tools.
- It first requires a `tools: ` line there (it matches line 6), so a missing line cannot pass.
- It then fails on any `mcp__` in the frontmatter, so a Render tool added to the line, or listed under it, still makes it exit 1.

All paths are under /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-275, except `build/rc-275-2.txt`, which is /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/rc-275-2.txt.
