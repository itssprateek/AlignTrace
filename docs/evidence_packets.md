# Static scenario evidence packets

After ingestion, run from the project root:

```bash
python -m alignment packet
```

The default case is `python-docx/features/api-open-document.feature:13`. Outputs are `packet.json` and `packet.md` under `data/processed/evidence/api-open-document-13`. Read the Markdown in VS Code. Human review fields remain blank; conditions must be annotated separately.

The command verifies generated input hashes against the ingestion summary, verifies linked source hashes and revisions, parses Python without executing it, and identifies literal step candidates inside linked source files. It records decorated function spans, direct Python assert statements, pass-only bodies, one-hop helper candidates and unresolved calls. Assertions inside nested definitions or unrelated neighbouring functions are excluded.

This is a deliberately limited static matcher, not a complete Behave resolver. Plain Examples tables are expanded row by row, including multiple Examples blocks. Untyped named fields such as `{style_name}` capture strings from concrete step text; their names need not match the Examples header. Python conversions such as `int(level)` are preserved in the source, not executed. Typed/custom fields, regular-expression patterns, escaped table cells, tagged Examples, dynamic bindings, attribute calls and global registration are not resolved. Detected local matcher/type configuration disables parameter matching conservatively. A match is a candidate, not confirmation of runtime binding. Helpers may contain conditional assertions; source presence does not prove execution, reachability, sufficient validation or correct argument flow. No completeness, route or conflict label is inferred.

For the heading outline run:

```bash
python -m alignment packet --instance-id 'python-docx/features/doc-add-heading.feature:14' --output data/processed/evidence/doc-add-heading-14-v2
```

The packet has `example_cases` with table/row identities, substituted Gherkin, captured decorator parameters and source spans. All five heading rows retain the same `parent_family_id`. This is a minimum grouping constraint, not a completed dependency partition: shared assertion logic may connect other scenarios. Existing ordinary-scenario packets keep their flat `steps` structure. Summary assertion counts are per expanded case and may repeat the same source assertion; they are not independent assertions or research sample counts.

Existing output directories are refused. For another case use `--instance-id '...' --output data/processed/evidence/another-case`. Keep generated packets out of Git until upstream licence notices have been reviewed. Never feed framework decisions to an independent annotator as reference labels.
