# Contributing to VPS Builder

Thank you for your interest in contributing to VPS Builder! This document provides guidelines and instructions for contributing.

## 🤝 How to Contribute

### Reporting Bugs

If you find a bug, please create an issue with:
- A clear, descriptive title
- Steps to reproduce the problem
- Expected behavior vs actual behavior
- Your environment (OS, Python version, browser, etc.)
- Any relevant logs or screenshots

### Suggesting Features

Feature requests are welcome! Please:
- Check if the feature has already been requested
- Clearly describe the feature and its use case
- Explain why it would be useful to most users

### Pull Requests

1. **Fork the repository**
   ```bash
   git clone https://github.com/Cbetts1/Let-s-.git
   cd Let-s-.git
   ```

2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Follow the existing code style
   - Add comments for complex logic
   - Update documentation if needed

4. **Test your changes**
   - Ensure the application still runs
   - Test new features thoroughly
   - Check for any breaking changes

5. **Commit with clear messages**
   ```bash
   git commit -m "Add feature: your feature description"
   ```

6. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create a Pull Request**
   - Provide a clear description of changes
   - Reference any related issues
   - Be responsive to review feedback

## 📝 Code Style Guidelines

### Python (Backend)

- Follow PEP 8 style guide
- Use type hints where appropriate
- Keep functions focused and single-purpose
- Add docstrings to public functions
- Use meaningful variable names

Example:
```python
def calculate_build_duration(start_time: str, end_time: str) -> float:
    """
    Calculate build duration in seconds.
    
    Args:
        start_time: ISO 8601 timestamp
        end_time: ISO 8601 timestamp
    
    Returns:
        Duration in seconds
    """
    # Implementation here
```

### JavaScript (Frontend)

- Use modern ES6+ features
- Prefer `const` over `let`, avoid `var`
- Use meaningful variable and function names
- Add comments for complex UI logic
- Keep functions small and focused

Example:
```javascript
/**
 * Renders a file tree node and its children recursively.
 * @param {FileNode} node - The node to render
 * @param {HTMLElement} container - Parent element
 * @param {number} depth - Nesting depth for indentation
 */
function renderFileNode(node, container, depth) {
    // Implementation here
}
```

### CSS

- Use CSS custom properties for theming
- Follow BEM naming when appropriate
- Keep selectors specific but not overly complex
- Group related styles together
- Comment complex layouts

## 🏗️ Project Structure

Understanding the codebase:

```
backend/
├── main.py           # FastAPI entry point
├── config.py         # Configuration management
├── models.py         # Pydantic data models
├── routers/          # API endpoints
│   ├── projects.py   # Project CRUD
│   ├── files.py      # File operations
│   ├── ai.py         # AI chat
│   └── builds.py     # Build & deploy
└── services/         # Business logic
    ├── project_service.py
    ├── file_service.py
    ├── ai_service.py
    └── build_service.py

frontend/
├── index.html        # Main HTML structure
├── css/
│   └── app.css       # Styling
└── js/
    ├── api.js        # API client
    ├── app.js        # Main controller
    ├── projects.js   # Project management
    ├── editor.js     # Monaco editor
    ├── chat.js       # AI chat
    └── builds.js     # Build system
```

## 🧪 Testing

Currently, VPS Builder doesn't have a formal test suite. Contributions to add testing are welcome!

When making changes:
1. Manually test the feature in a browser
2. Test API endpoints with curl or Postman
3. Verify builds still work
4. Check for console errors
5. Test on different screen sizes

## 📋 Pull Request Checklist

Before submitting:
- [ ] Code follows project style guidelines
- [ ] Changes have been tested locally
- [ ] Documentation has been updated
- [ ] Commit messages are clear and descriptive
- [ ] No unnecessary files are included
- [ ] Changes don't break existing functionality

## 🎯 Good First Issues

Looking to contribute but not sure where to start? Look for issues tagged with:
- `good first issue` - Great for newcomers
- `help wanted` - Community contributions welcome
- `documentation` - Improve docs and guides

## 💡 Feature Ideas

Some areas where contributions would be valuable:
- Test suite (pytest for backend, Jest for frontend)
- Project templates (React, Vue, static sites, etc.)
- Additional AI providers
- File search functionality
- Git integration
- Multi-user support with authentication
- Project sharing/collaboration
- Mobile-responsive improvements
- Dark/light theme toggle
- Keyboard shortcuts
- Build notifications
- Activity logging

## 📞 Getting Help

- Open an issue for bugs or questions
- Check existing issues for similar problems
- Review the README and DEPLOYMENT docs

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for helping make VPS Builder better! 🚀
