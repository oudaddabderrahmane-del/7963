# 7963 Platform - Contribution Guide

## Getting Started

1. Fork the repository
2. Clone your fork
3. Create a feature branch

```bash
git clone https://github.com/your-username/7963.git
cd 7963
git checkout -b feature/amazing-feature
```

## Development Setup

### Backend
```bash
cd backend/fastapi
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Code Style

### Python
- Use Black for formatting
- Follow PEP 8 guidelines
- Type hints required
- Docstrings for public functions

```bash
black app/
isort app/
mypy app/
```

### TypeScript/JavaScript
- Use Prettier for formatting
- ESLint for linting
- Follow conventional commits

```bash
npm run lint
npm run format
```

## Commit Messages

Follow conventional commits:
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation
- `style:` Formatting
- `refactor:` Code restructuring
- `test:` Tests
- `chore:` Build/dependencies

Example:
```
feat: add user follow/unfollow functionality
fix: resolve database connection timeout issue
docs: update API documentation
```

## Pull Request Process

1. Update documentation
2. Add tests for new features
3. Ensure all tests pass
4. Update CHANGELOG.md
5. Submit PR with clear description

### PR Title Format
```
[TYPE] Brief description

feat: Add livestream WebSocket support
fix: Resolve JWT token refresh issue
docs: Update deployment guide
```

### PR Description Template
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests added
- [ ] Integration tests added
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Documentation updated
- [ ] No breaking changes
- [ ] Tests pass locally
```

## Testing

### Backend Tests
```bash
cd backend/fastapi
pytest
pytest -v  # Verbose
pytest --cov  # Coverage
```

### Frontend Tests
```bash
cd frontend
npm test
npm run test:coverage
```

## Documentation

Update documentation for:
- New API endpoints
- Configuration changes
- Database schema changes
- Feature additions

## Report Issues

Use GitHub Issues with:
- Clear, descriptive title
- Steps to reproduce
- Expected vs actual behavior
- Screenshots if applicable
- Environment details

## Code Review

Be respectful and constructive:
- Review code thoroughly
- Suggest improvements kindly
- Test locally if possible
- Approve changes with confidence

## Performance Guidelines

- Minimize database queries
- Use caching appropriately
- Optimize frontend bundle size
- Profile before and after changes

## Security Guidelines

- Validate all user inputs
- Use parameterized queries
- Implement proper authentication
- Follow OWASP top 10
- Never commit secrets

## Database Changes

- Use migrations for schema changes
- Write rollback migrations
- Test migrations in dev/staging
- Update schema documentation

## Release Process

1. Update version number
2. Update CHANGELOG.md
3. Create release branch
4. Tag release
5. Update documentation
6. Announce release

Version format: `MAJOR.MINOR.PATCH`

## Questions?

- Check existing issues/discussions
- Review documentation
- Ask in GitHub Discussions
- Email: support@7963.com

Thank you for contributing!
