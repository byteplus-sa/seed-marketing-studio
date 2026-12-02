# Shared library

Brand kits and approved talent are reused across campaigns. They live once in a
workspace-level `library/` and each campaign **pins** the exact version it uses
by SHA-256 in its `project.md`. The library is local production state, like
`projects/`: it is never committed or published.

## Layout

```
library/
  brands/<brand-id>/
    brand.json          # brand-kit schema
    assets/             # logo files, fonts/ (hashed in brand.json)
    decisions/          # approval decision records
  talent/<talent-id>/
    talent.json         # talent entry (format below)
    refs/               # selected source images
    decisions/          # library approval records
```

IDs are lowercase kebab-case and equal their directory names. This workspace
`library/` is distinct from `projects/<project>/library/`, which holds a
project's reusable music, SFX and ambience.

`library/` stays local and uncommitted. It holds client identity files, font
files under license terms and account-scoped asset IDs;
none of these belong in a public repository.

## Brand kits

The record format is the
[brand-kit schema](schemas/brand-kit.schema.json); building, validating and
approving a kit follows the `brand-kit` skill. Summary:

- Values come from the brand's own site, user-supplied files or manual input;
  unknown values stay null and are listed in `missing`.
- Logos and fonts are acquired (brand-owned or user-supplied), stored under
  `assets/` with SHA-256 and source; fonts carry a license.
- A kit is `draft` until approved under the approving project's
  `approval_mode`, with `approval.decision_ref` pointing into `decisions/`.
  That library approval makes the entry eligible for pinning; it never
  approves the kit for another campaign (see
  [campaign acceptance](#campaign-acceptance)).
- Any edit returns the kit to `draft` until re-approved and changes its pin.

## Talent

A talent entry records a reusable on-camera identity. Use a selected source image or video directly when the operation supports its role. For an explicitly selected library asset, retain its provider ID, status and project scope.

```json
{
  "schema_version": 1,
  "talent_id": "river-host",
  "display_name": "River",
  "route": "direct_reference",
  "identity_descriptor": "exact canonical descriptor copied into prompts",
  "references": [
    {"source_path": "refs/front_closeup_v01.png", "source_sha256": "64 lowercase hex", "view": "front close-up"}
  ],
  "status": "draft | approved",
  "approval": {"mode": "approve_for_me | ask_for_approval", "actor": "agent | user", "decision_ref": "decisions/...", "decided_at": "ISO-8601"}
}
```

Use the current selected reference and honor any limits supplied with it. For a registered reference, verify its status is `Active` and the asset belongs to the selected account and project (`talent.authorized`). Existing entries using `assets` may continue to bind those assets. A changed source needs a new hash and campaign pin.

## Pinning in a campaign

A campaign records the library entries it uses in `project.md` frontmatter:

```yaml
library_pins:
  brands:
    acme-home:
      path: library/brands/acme-home/brand.json
      sha256: <output of brand_kit.py pin>
      pinned_at: 2026-10-17T10:00:00Z
      acceptance_ref: decisions/library_acme-home_acceptance.json
  talent:
    river-host:
      path: library/talent/river-host/talent.json
      sha256: <SHA-256 of talent.json bytes>
      pinned_at: 2026-10-17T10:00:00Z
      acceptance_ref: decisions/library_river-host_acceptance.json
```

- **Brand pin** = the canonical SHA-256 printed by
  `brand_kit.py pin` (sorted-key, compact UTF-8 JSON of `brand.json`). It
  covers asset bytes transitively because `brand.json` records each asset's
  hash and `validate` checks them.
- **Talent pin** = the SHA-256 of the `talent.json` file bytes.
- Production generation and delivery use **approved** entries only. A
  prompt-only draft may pin a draft brand kit and says so.
- **Pins stay current** (`library.pin_current`): before each use, a consumer
  re-computes the pin and compares it with `project.md`
  (`brand_kit.py pin --expect <sha256>` for brands). A mismatch stops the
  step. Check the shared entries used by the request against its ordered
  inputs and the campaign manifest. If a request uses no shared entries,
  record a passing check citing those inputs and their direct sources.
  A direct presenter reference uses its ordinary source hash and selection.
  A missing or stale pin for a shared brand or talent entry fails the check.
- Re-pinning is a deliberate, recorded campaign change: update `project.md`,
  then revalidate dependent prompts, deterministic renders and reviews that
  used the old values. Never re-pin silently to clear a mismatch.

## Campaign acceptance

**Each campaign records its own mode-authorized acceptance of every pinned
library entry; it never inherits the library entry's approval or another
campaign's.** This applies the
[element identification](element-identification.md) rule that an approval is
never copied across projects.

- Under `ask_for_approval`, the acceptance is a user decision whose record
  quotes the user's own chat words.
- Under `approve_for_me`, the acceptance is an agent decision record bound to
  the pinned SHA-256, written after the agent inspects the entry for this
  campaign's brief.
- The record lives in the campaign (`acceptance_ref` in the pin) and names the
  pin it accepts. A re-pin needs a new acceptance.
- The library entry's own approval record stays where it is: it shows the
  entry is eligible, not that this campaign accepted it.
- Honor any stated campaign or territory limits.

## Git policy

`library/` must be listed in the repository's ignore rules next to
`/projects`, and nothing under it is staged by default. Share a kit with
another workspace by handing over the folder through an authorized channel,
not by committing it.
