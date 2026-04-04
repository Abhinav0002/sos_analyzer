# Contributing to SOS Report Analyzer

First off, thank you for considering contributing to the SOS Report Analyzer! It's people like you that make this tool better for everyone.

## 🎯 Ways to Contribute

### 1. Report Bugs
Found a bug? Please open an issue with:
- Clear title describing the problem
- Steps to reproduce
- Expected vs actual behavior
- SOS report details (RHEL version, size)
- Python version and OS
- Error messages/logs

### 2. Suggest Features
Have an idea? Open an issue with:
- Clear description of the feature
- Use case and benefits
- Example usage (if applicable)

### 3. Write Code
Submit a pull request with:
- New analyzers
- Bug fixes
- Performance improvements
- Documentation updates

### 4. Improve Documentation
Help others by:
- Fixing typos
- Adding examples
- Clarifying instructions
- Translating docs

## 🚀 Getting Started

### Development Setup

```bash
# Fork and clone the repository
git clone https://github.com/YOUR_USERNAME/sos-analyzer.git
cd sos-analyzer

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run verification
python verify_install.py
```

### Project Structure

```
sos_analyzer/
├── analyzers/          # Add new analyzers here
│   ├── base_analyzer.py
│   └── *_analyzer.py
├── utils/              # Utility modules
├── dashboard/          # Streamlit dashboard
└── tests/             # Unit tests (to be added)
```

## 📝 Coding Guidelines

### Python Style

- Follow **PEP 8** style guide
- Use **type hints** where possible
- Keep functions focused and small
- Add **docstrings** for public methods

**Example:**

```python
from typing import List
from .base_analyzer import BaseAnalyzer, Finding

class MyAnalyzer(BaseAnalyzer):
    """Analyzes XYZ component for issues.
    
    This analyzer checks for common issues in XYZ by:
    - Reading configuration files
    - Parsing log files
    - Validating settings
    """
    
    def analyze(self) -> List[Finding]:
        """Perform XYZ analysis and return findings.
        
        Returns:
            List of Finding objects with detected issues
        """
        self.findings = []
        
        # Your analysis logic here
        
        return self.findings
```

### Commit Messages

Follow **Conventional Commits** format:

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, no logic change)
- `refactor`: Code refactoring
- `test`: Adding tests
- `chore`: Maintenance tasks

**Examples:**

```bash
feat(analyzer): add iSCSI configuration analyzer

- Check iSCSI initiator configuration
- Detect timeout issues
- Validate target connectivity

fix(parser): handle permission errors during extraction

Previously would fail on files with no read permissions.
Now automatically fixes permissions during extraction.

Closes #42

docs(readme): add troubleshooting section
```

## 🔍 Adding a New Analyzer

### Step 1: Create Analyzer File

Create `analyzers/mycomponent_analyzer.py`:

```python
from typing import List
from .base_analyzer import BaseAnalyzer, Finding

class MyComponentAnalyzer(BaseAnalyzer):
    """Analyzes MyComponent for common issues."""
    
    def analyze(self) -> List[Finding]:
        """Perform analysis."""
        self.findings = []
        
        self._check_configuration()
        self._check_errors()
        
        return self.findings
    
    def _check_configuration(self):
        """Check configuration issues."""
        config_file = self.parser.find_file('mycomponent.conf', 'etc')
        if not config_file:
            self.add_finding(
                severity='MEDIUM',
                category='MyComponent',
                title='Configuration file missing',
                description='MyComponent configuration not found',
                affected_resources=[],
                recommendation='Install and configure MyComponent'
            )
    
    def _check_errors(self):
        """Check for errors in logs."""
        logs = self.parser.get_log_file('mycomponent.log')
        if logs:
            error_count = logs.count('ERROR')
            if error_count > 10:
                self.add_finding(
                    severity='HIGH',
                    category='MyComponent',
                    title='Multiple errors detected',
                    description=f'Found {error_count} errors in logs',
                    affected_resources=[],
                    recommendation='Review logs and fix errors'
                )
```

### Step 2: Register Analyzer

Edit `analyzers/__init__.py`:

```python
from .mycomponent_analyzer import MyComponentAnalyzer

__all__ = [
    # ... existing analyzers
    'MyComponentAnalyzer',
]
```

Edit `analyzer.py`:

```python
from analyzers.mycomponent_analyzer import MyComponentAnalyzer

# In analyze() method:
analyzers = [
    # ... existing analyzers
    MyComponentAnalyzer(self.parser),
]
```

### Step 3: Test Your Analyzer

```python
# Create a test script
from analyzer import SOSAnalyzer

analyzer = SOSAnalyzer('/path/to/test-sosreport.tar.xz')
results = analyzer.analyze()

# Check for your analyzer's findings
for finding in analyzer.findings:
    if finding.category == 'MyComponent':
        print(f"{finding.severity}: {finding.title}")
```

### Step 4: Document Your Analyzer

Update `README.md` and `ARCHITECTURE.md` to include your new analyzer.

## 🧪 Testing

Currently, testing is manual. We welcome contributions to add automated testing!

### Manual Testing Checklist

- [ ] Analyzer runs without errors
- [ ] Findings have appropriate severity levels
- [ ] Recommendations are actionable
- [ ] Works with different SOS report versions
- [ ] Handles missing data gracefully
- [ ] No false positives on healthy systems

### Future: Automated Testing

We plan to add:
- Unit tests with pytest
- Sample SOS reports for testing
- CI/CD pipeline
- Code coverage reporting

**Want to help?** Adding test infrastructure is a great contribution!

## 📋 Pull Request Process

### Before Submitting

1. ✅ Test your changes thoroughly
2. ✅ Update documentation
3. ✅ Follow code style guidelines
4. ✅ Write clear commit messages
5. ✅ Check for conflicts with main branch

### Submitting

1. **Create a branch**
   ```bash
   git checkout -b feature/my-new-analyzer
   ```

2. **Make your changes**
   ```bash
   git add .
   git commit -m "feat(analyzer): add MyComponent analyzer"
   ```

3. **Push to your fork**
   ```bash
   git push origin feature/my-new-analyzer
   ```

4. **Open a Pull Request**
   - Use a clear title
   - Describe what changed and why
   - Reference any related issues
   - Add screenshots if UI changes

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Code refactoring

## Testing
How was this tested?

## Checklist
- [ ] Code follows style guidelines
- [ ] Documentation updated
- [ ] Tested with sample SOS reports
- [ ] No breaking changes
```

## 🎨 Dashboard Contributions

For dashboard improvements:

1. Test changes locally with `streamlit run dashboard/app.py`
2. Ensure responsive design (works on different screen sizes)
3. Follow Streamlit best practices
4. Maintain existing color scheme and styling

## 📚 Documentation Standards

### Code Comments

```python
# Good: Explains WHY, not WHAT
# Skip symlinks as they can't be analyzed for health
if not path.is_file():
    continue

# Bad: States the obvious
# Check if path is a file
if not path.is_file():
    continue
```

### Docstrings

```python
def analyze_component(self, component_name: str) -> List[Finding]:
    """Analyze a specific storage component.
    
    Args:
        component_name: Name of the component to analyze (e.g., 'lvm', 'raid')
    
    Returns:
        List of Finding objects representing issues found
    
    Raises:
        ValueError: If component_name is not recognized
    """
```

## 🤔 Questions?

- 💬 Open a [Discussion](../../discussions)
- 📧 Or create an issue with the `question` label

## 🏆 Recognition

Contributors will be:
- Listed in the README
- Mentioned in release notes
- Given credit in commit history

Thank you for making SOS Report Analyzer better! 🎉
