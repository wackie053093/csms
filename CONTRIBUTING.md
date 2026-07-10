# Contributing to CSMS

Thank you for considering contributing to the College Schedule Management System!

## Code of Conduct

Please note that this project is released with a [Contributor Code of Conduct](CODE_OF_CONDUCT.md). By participating in this project you agree to abide by its terms.

## How to Contribute

### Reporting Bugs

- Check if the bug has already been reported in [Issues](https://github.com/wackie053093/csms/issues)
- If not, create a new issue with:
  - Clear descriptive title
  - Steps to reproduce
  - Expected behavior
  - Actual behavior
  - Screenshots/logs if applicable
  - Environment details (OS, browser, versions)

### Suggesting Features

- Check if the feature has been suggested in [Issues](https://github.com/wackie053093/csms/issues)
- Create a new issue with:
  - Clear use case
  - Expected behavior
  - Benefits
  - Possible implementation approach

### Pull Requests

1. **Fork the repository**
   ```bash
   git clone https://github.com/wackie053093/csms.git
   cd csms
   ```

2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Follow code style guidelines
   - Add tests for new functionality
   - Update documentation

4. **Commit your changes**
   ```bash
   git commit -m "feat: add descriptive message"
   ```

5. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

6. **Create a Pull Request**
   - Use descriptive title and description
   - Reference related issues
   - Ensure all checks pass

## Development Setup

See [docs/INSTALLATION.md](docs/INSTALLATION.md) for detailed setup instructions.

## Code Style Guidelines

### Python (Backend)
- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/)
- Use type hints
- Max line length: 100 characters
- Use black for formatting

```bash
black app/ tests/
flake8 app/ tests/
mypy app/
```

### TypeScript (Frontend)
- Follow [Airbnb Style Guide](https://github.com/airbnb/javascript)
- Use ESLint and Prettier
- Max line length: 100 characters

```bash
npm run lint
npm run format
```

## Testing Requirements

### Backend
- Write unit tests for all business logic
- Maintain >80% code coverage
- Run: `pytest tests/ --cov=app`

### Frontend
- Write unit tests for components
- Write integration tests for features
- Run: `npm run test`

## Documentation

- Update README.md if needed
- Add JSDoc/docstrings to functions
- Update API docs for endpoint changes
- Keep user manual updated

## Commit Message Format

Use conventional commits:

```
type(scope): subject

body

footer
```

**Types:** feat, fix, docs, style, refactor, test, chore

**Examples:**
- `feat(scheduler): add AI schedule optimization`
- `fix(auth): resolve JWT token validation bug`
- `docs(api): update authentication endpoints`

## Review Process

All PRs will be reviewed by maintainers:
1. Code quality and style
2. Test coverage
3. Documentation
4. Performance impact
5. Security considerations

## Questions?

- Open an issue with the question tag
- Check existing documentation
- Contact maintainers

Thank you for contributing! 🎉
