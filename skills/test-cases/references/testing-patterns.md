# Testing Patterns & Quality

## Design Patterns

### AAA (Arrange-Act-Assert)
1. **Arrange** — Set up preconditions and test data
2. **Act** — Execute the action being tested
3. **Assert** — Verify expected results

### Equivalence Partitioning
Group inputs into classes, test one representative from each:
- Valid class, Invalid class, Boundary values
- Example for age (18-100): valid=50, invalid=17, boundary=18,100

### State Transition Table
For stateful features, create transition table:

| Current State | Action | Next State | TC ID |
|--------------|--------|------------|-------|
| Logged Out | Login OK | Logged In | TC-ST-001 |
| Logged In | Logout | Logged Out | TC-ST-002 |

## Quality Indicators

### Good TCs
- Maps to requirement, tests behavior (not implementation)
- Clear executable steps, measurable expected results
- Independent, repeatable, deterministic

### Bad TCs
- Tests implementation details, vague steps
- Unmeasurable results, depends on order
- Flaky, environment-dependent

## Common Pitfalls

1. Testing implementation instead of behavior
2. Incomplete edge case coverage
3. Missing error scenarios
4. Vague expected results
5. Test interdependencies
6. Ignoring state transitions
7. Over-testing trivial code

## File Organization

```
tests/
├── <feature>-test-cases.md     # Per feature
├── <module>-test-cases.md      # Per module
└── integration-test-cases.md   # Cross-feature
```
