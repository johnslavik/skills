---
name: code-walkthrough
description: ALWAYS invoke after finishing any investigation, root-cause analysis, spike or code exploration. Presents the result as a step-by-step walkthrough artifact. Every numbered step is a file:line that opens in Zed when clicked, and the prose refers back to steps by number. Use when explaining how code works across files or services ("why does X happen", "how does A depend on B", "where is this set"), when presenting an investigation or root-cause analysis for the user to follow in their editor, or when the user asks for "the analysis with links", "walkthrough", or "krok po kroku".
---

# Code walkthrough

The user reads an analysis by opening every referenced line in Zed, in order. The deliverable is a published Artifact where each step is a clickable `zed://file/<abs path>:<line>` link. Prose references steps by number, so the text and the code stay in sync.

## Format (keep it exactly)

1. **Title and lede.** The title is the question being answered, or the ticket plus its subject. The lede is one sentence with the answer.
2. **Lettered sections (A, B, C, …)**, each one link in the causal chain, in the order that data or control flows: where the value originates, how it is transported, where it is applied, what the runtime did.
   - Each section has a `steps` table. Number steps continuously across sections (1..N), never restarting.
   - Each step has a short label (`file.py:123`), the repo, and one sentence saying what the reader will *see* there. Quote the key expression in backticks.
   - End a section with a one-line **conclusion** callout when it establishes a fact the later sections rely on.
3. **Runtime section (what actually happened)**, when there's a trace or incident: steps for the tools or functions involved, then a numbered `flow` of events.
4. **Corrections.** If an earlier claim in the conversation turned out wrong, add a `correction` callout that names it and cites the steps that disprove it. Never quietly drop a wrong claim.
5. **Conclusions table.** Columns: change, where (with step refs), assessment, using pills `sure` / `unsure` / `no`.
6. **Next step callout.** One concrete action.

Every step referenced anywhere must exist in a steps table. No orphan numbers.

**Language: English always.** Every text field can be a plain string (English) or `{"en": "...", "pl": "..."}`. Include both languages when the audience needs them. When any `pl` value is present, the page shows an EN/PL switch, with English as the default and the viewer's choice remembered. Never publish a Polish-only walkthrough. Keep sentences short and plain, with no filler, in both languages.

## Procedure

1. **Verify every location before writing.** Read each file and line with `sed -n` or `grep -n` in the exact checkout the user will open: the worktree, or `.venv` for dependencies. Line numbers must point at the meaningful line, such as the `def`, the assignment, or the `min(...)`, not at a blank line or a docstring start. Use absolute paths.
2. **Write the data file** in the scratchpad. Use `data.json` with the schema below.
3. **Build:** `python3 <skill-dir>/build.py <data.json> <scratchpad-dir>`, where `<skill-dir>` is the directory containing this SKILL.md. It fails if a path is missing or a line is past the end of its file. Fix the data and rebuild.
4. **Publish** the generated `.html` with the Artifact tool, passing `icon: "code"` and a one-sentence `description`. To update it, republish the same file path.
5. **Reply in the terminal** in English with the artifact link, plus the fallback command `!<out_dir>/zo <n>`. Links use `target="_blank"` because navigating the artifact iframe to `zed://` shows "This content is blocked". Custom-scheme links may still be blocked, so the fallback matters. The local `.html` copy, opened with `open <file>`, is a plain page without the frame, where `zed://` works. Warn that there must be no space after `!`. Don't repeat the whole analysis in the terminal unless asked.

## Nested cards (always include)

Add a top-level `glossary` to data.json. Every domain term (e.g. segment, projection, serializer) gets an entry; the page auto-links its aliases in all prose, and hovering opens a card with the explanation plus step links. Terms inside a card open child cards. Entry: `{"kind", "title", "body", "refs": [step numbers], "aliases": [...], "example": {"code", "caption", "step"}}`. Every card needs a concrete illustrative `example` (real input/output taken from the code or tests, with `step` linking to where it comes from). Add a top-level `symbols` map (`{"_link_segments": 8}`) so every backticked function or class name on the page links to its step; each text field may be `{en, pl}`, and `aliases` may be `{"en": [...], "pl": [...]}` (include Polish inflections). Write each body as causal prose: lead with the term's role and use in the system, then say why it matters ("because X, so Y"), with inline `[[n]]` links to the code steps that show it (not only the refs chips). Use other glossary terms so cards chain. Aim for 10 to 20 entries. Hover/tap/focus behaviour lives in `template.html`.

## data.json schema

```json
{
  "title": {"en": "Where the output limit comes from", "pl": "Skąd pochodzi limit wyjścia"},
  "slug": "output-limit-walkthrough",
  "eyebrow": "Configuration",
  "lede": "The output limit is set to 4096 in the project configuration.",
  "scheme": "zed",
  "sections": [
    {
      "id": "A",
      "heading": "Where the limit is set",
      "blocks": [
        {"type": "steps", "items": [
          {"n": 1, "path": "/path/to/project/config.py", "line": 167,
           "label": "config.py:167", "repo": "example-project",
           "what": "Global limit: `max_output_tokens = 4096`."}
        ]},
        {"type": "callout", "kind": "conclusion", "title": "Conclusion",
         "text": "The configured limit is 4096 ([[1]])."}
      ]
    },
    {
      "id": "B",
      "heading": "What this means",
      "blocks": [
        {"type": "callout", "kind": "correction", "title": "Correction",
         "items": ["The limit is 4096, not the previously assumed 2048 ([[1]])."]},
        {"type": "table", "columns": ["Change", "Where", "Assessment"],
         "rows": [["Raise the limit", "Configuration, [[1]]", {"pill": "unsure", "text": "needs verification", "note": "check downstream limits first"}]]},
        {"type": "flow", "items": ["The application starts.", "The configuration sets the limit ([[1]])."]},
        {"type": "callout", "kind": "next", "title": "Next step", "text": "Check downstream limits before changing the configuration."}
      ]
    }
  ]
}
```

Block types are `steps`, `text`, `flow`, `callout` (with `kind` set to `conclusion`, `correction` or `next`) and `table`. Inline markup: `` `code` ``, `**bold**`, and `[[n]]`, which renders a link to step n.

## Opening in Zed so go-to-definition works

Loose files opened into whatever window is active may have no project root. The Python language server then can't find a `.venv`, and jump-to-source fails. Open each file in its project context.

- `build.py` gives every step a `root`: the nearest ancestor with `pyproject.toml` plus `.venv`. A file inside a `.venv` belongs to the project that owns that venv. Subprojects with their own venv become their own root. Override `root` per step in data.json if detection picks wrong.
- Clicking "via localhost" opens the file and its root through the opener. The terminal fallback `zo roots` opens the roots too. The collapsed "Teammates: make these links open on your machine" box in `template.html` holds a copy-ready prompt that makes a teammate's Claude build their own bridge, remap the author's paths to their clones and open their editor. Keep it, and update the prompt if the link format changes.

## How links reach Zed

The main step links (and `[[n]]` refs, symbols, card chips) are direct `zed://file/<path>:<line>` links. The localhost opener is available as a subtle "via localhost" button on each step row.

If an artifact host blocks `zed://` navigation, the "via localhost" button points at `zed_opener.py` on `http://127.0.0.1:17311/open?path=…&line=…&root=…`. That runs the Zed CLI and opens each project root in its own window the first time it is seen.

- Start it from the project or workspace directory with `python3 <skill-dir>/zed_opener.py`.
- It binds 127.0.0.1 only, opens only existing paths under its startup directory, and only ever runs the Zed CLI. For multiple projects, start it from their common workspace directory.
- If it isn't running, links show "can't connect". The page footer says how to start it, and the `zo` script is the fallback.

## Notes

- Both helper scripts use `zed` from `PATH`. Set `ZED_CLI` to an executable path or command name to override it; set it before building to configure the generated `zo` script too.
- Dependency code lives in the project's `.venv`. Link it there, since that's the version actually running.
- Link into the worktree the reader has open, not a different checkout.
