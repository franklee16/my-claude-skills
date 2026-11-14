# Username variants

How to turn a name into handle candidates. Every variant costs one full pass over
~400 sites, so rank hard and cut aggressively.

## Order of preference

1. **Handles the user already knows.** Always first, always checked.
2. **The obvious form of the name.** `firstname`, `firstnamelastname`, `f.lastname`.
3. **Separator variants.** `first.last`, `first_last`, `first-last`, `firstlast`.
4. **Initials.** `flastname`, `f.lastname`, `f_lastname`, `fl`.
5. **Name + context.** `firstnamecity`, `firstname_occupation` — only when the user gave a
   city, school or employer and the handle plausibly embeds it.
6. **Handle variants of a known handle.** If the user knows `jdoe`, then `jdoe`, `j_doe`,
   `jdoe1`, `jd`, `jdoe_real`.

## Patterns that rarely work

Skip these unless the user asks for a wide sweep — they generate mostly misses:

- `the<firstname>`, `iam<firstname>`, `real<firstname>`, `<firstname><lastname><year>`
- `firstname.lastname.123`, `firstname_lastname_2001`
- Handles in a different script from a name in Latin script, unless the user writes
  their name that way

## Site conventions worth knowing

The same handle resolves differently across sites. When the user cares about a
specific platform, note that the same handle resolves differently across sites —
the CLI interpolates each site's own URL template, so one handle can be valid on
GitHub and invalid on a site with a length or charset rule.

Common constraints:

| Constraint | Sites | Effect |
|---|---|---|
| No underscores | GitHub, Reddit, Instagram | `first_last` becomes `Illegal` — the CLI skips the request entirely |
| Letters and digits only | Many forums | Hyphens and dots rejected |
| Minimum length (often 3) | Some sites | Short initials become `Illegal` |

The `Illegal` status means the handle never reached the site, so it is not evidence
of anything.

## The `{?}` wildcard

The Sherlock CLI expands `first{?}last` into three handles — `first_last`,
`first-last`, `first.last` — in a single invocation. Use it when only the separator
is uncertain and you want all three regardless of hit rate.

Caveat: expanded handles are checked but the merged results attribute them to
their expanded form, so the report shows `first_last` rather than `first{?}last`.
That is usually what you want anyway.

## Presenting the list

Show a table: handle, why it is plausible, and confidence. Cap it at ~15 and say
what was cut. Typical reason to cut: "6 handles combining your name with 'HKU' or
'CityU' — I can add those back if you want them checked."

Ask which to keep before running. A full pass over ~400 sites takes roughly
80 seconds per handle, so 15 handles is about 20 minutes of wall clock at the
default parallelism.
