# Contributing

## Philosophy

**Safety first.** **Clean code.** **Savant-level execution.**

## Process

1. Fork → Feature branch → Implement → Test → PR
2. All changes must maintain safety guarantees
3. Add tests for new functionality
4. Follow existing code patterns

## Standards

- **Code:** Black formatting, type hints, comprehensive tests
- **Safety:** Multi-layer validation, defensive programming only
- **Performance:** Profile before optimizing, measure impact
- **Documentation:** Code should be self-documenting

## Testing

```bash
python test_system.py           # System-level tests
python -m pytest tests/        # Unit tests
python main.py validate        # Config validation
```

## Areas of Interest

- **Creative autonomy** - New ways for agent self-expression
- **Safety systems** - Additional validation layers
- **Performance** - Memory optimization, action efficiency
- **Tool integration** - New macOS capabilities
- **Learning algorithms** - Better pattern recognition

## Not Interested In

- Windows/Linux support (macOS only by design)
- Destructive operations (defensive only)
- Complex UI frameworks (terminal-first philosophy)
- Breaking safety guarantees

---

*Quality over quantity. Purpose over features.*