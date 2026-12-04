# Scenario Outline implementation

Added bounded plain Examples expansion and untyped named parameter matching. The supplied heading example expands five rows and matches `{style_name}` even though the Examples header is `style`. Each expanded case keeps its parent family and blank human labels. This addresses a static matching false negative; it does not establish a missing test or verified runtime binding.

Regression checks cover the five heading rows, multiword values, parameter-name differences, repeated captures, malformed tables, multiple Examples blocks and family preservation. Tests use source fixtures based on the inspected example, not an upstream execution. Local real-data packet generation remains the next verification step.
