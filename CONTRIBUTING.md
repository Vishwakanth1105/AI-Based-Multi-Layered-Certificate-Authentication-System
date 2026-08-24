# Contributing to CredBuddy

Thank you for your interest in contributing to CredBuddy! We welcome contributions from the community.

## How to Contribute

### Reporting Bugs

If you find a bug, please create an issue with:
- Clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Screenshots if applicable
- Environment details (OS, Python version, etc.)

### Suggesting Features

Feature requests are welcome! Please:
- Check if the feature already exists
- Provide clear use case
- Explain expected behavior
- Consider implementation details

### Pull Requests

1. **Fork the repository**
2. **Create a feature branch**
   ```bash
   git checkout -b feature/YourFeature
   ```
3. **Make your changes**
   - Follow existing code style
   - Add tests for new features
   - Update documentation
4. **Commit with clear messages**
   ```bash
   git commit -m "Add: Description of feature"
   ```
5. **Push to your fork**
   ```bash
   git push origin feature/YourFeature
   ```
6. **Create Pull Request**
   - Describe your changes
   - Reference related issues
   - Wait for review

## Development Setup

See [QUICKSTART.md](docs/QUICKSTART.md) for setup instructions.

## Code Style

### Python (Backend)
- Follow PEP 8
- Use type hints
- Maximum line length: 100
- Use black for formatting

### JavaScript (Frontend)
- Follow ESLint rules
- Use functional components
- Prefer const over let
- Use meaningful variable names

## Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Commit Message Format

```
Type: Brief description

Detailed explanation (optional)

Closes #issue_number (if applicable)
```

**Types:**
- `Add`: New feature
- `Fix`: Bug fix
- `Update`: Improvement to existing feature
- `Docs`: Documentation changes
- `Refactor`: Code restructuring
- `Test`: Adding/updating tests
- `CI`: CI/CD changes

## Code Review Process

1. Automated tests must pass
2. At least one maintainer approval
3. No merge conflicts
4. Documentation updated if needed

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

## Questions?

Contact us at: support@credbuddy.com
