#!/usr/bin/env python3
"""
Installation Verification Script
Checks if all components are properly installed and functional
"""
import sys
import importlib
from pathlib import Path


def check_python_version():
    """Check Python version"""
    print("Checking Python version...", end=" ")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 7:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} (requires 3.7+)")
        return False


def check_dependencies():
    """Check if required packages are installed"""
    print("\nChecking dependencies:")

    dependencies = [
        ('streamlit', 'Streamlit'),
        ('pandas', 'Pandas'),
        ('plotly', 'Plotly'),
        ('dateutil', 'python-dateutil'),
        ('tabulate', 'Tabulate'),
    ]

    all_installed = True
    for module, name in dependencies:
        try:
            importlib.import_module(module)
            print(f"  ✅ {name}")
        except ImportError:
            print(f"  ❌ {name} (not installed)")
            all_installed = False

    return all_installed


def check_project_structure():
    """Check if all required files exist"""
    print("\nChecking project structure:")

    required_files = [
        'analyzer.py',
        'requirements.txt',
        'analyzers/__init__.py',
        'analyzers/base_analyzer.py',
        'analyzers/disk_analyzer.py',
        'analyzers/filesystem_analyzer.py',
        'analyzers/lvm_analyzer.py',
        'analyzers/multipath_analyzer.py',
        'analyzers/raid_analyzer.py',
        'utils/__init__.py',
        'utils/sos_parser.py',
        'dashboard/app.py',
    ]

    all_exist = True
    for file in required_files:
        path = Path(file)
        if path.exists():
            print(f"  ✅ {file}")
        else:
            print(f"  ❌ {file} (missing)")
            all_exist = False

    return all_exist


def check_imports():
    """Check if core modules can be imported"""
    print("\nChecking module imports:")

    # Add current directory to path
    sys.path.insert(0, str(Path.cwd()))

    modules = [
        ('utils.sos_parser', 'SOS Parser'),
        ('analyzers.base_analyzer', 'Base Analyzer'),
        ('analyzers.disk_analyzer', 'Disk Analyzer'),
        ('analyzers.filesystem_analyzer', 'Filesystem Analyzer'),
        ('analyzers.lvm_analyzer', 'LVM Analyzer'),
        ('analyzers.multipath_analyzer', 'Multipath Analyzer'),
        ('analyzers.raid_analyzer', 'RAID Analyzer'),
    ]

    all_imported = True
    for module, name in modules:
        try:
            importlib.import_module(module)
            print(f"  ✅ {name}")
        except Exception as e:
            print(f"  ❌ {name} ({str(e)})")
            all_imported = False

    return all_imported


def test_basic_functionality():
    """Test basic analyzer functionality"""
    print("\nTesting basic functionality:")

    try:
        from analyzers.base_analyzer import Finding

        # Create a test finding
        finding = Finding(
            severity='INFO',
            category='Test',
            title='Test Finding',
            description='This is a test',
            affected_resources=['test1'],
            recommendation='No action needed'
        )

        # Convert to dict
        finding_dict = finding.to_dict()

        if finding_dict['severity'] == 'INFO' and finding_dict['title'] == 'Test Finding':
            print("  ✅ Finding creation and serialization")
            return True
        else:
            print("  ❌ Finding data mismatch")
            return False

    except Exception as e:
        print(f"  ❌ Basic functionality test failed: {e}")
        return False


def print_summary(results):
    """Print summary of checks"""
    print("\n" + "=" * 60)
    print("VERIFICATION SUMMARY")
    print("=" * 60)

    all_passed = all(results.values())

    for check, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {check}")

    print("=" * 60)

    if all_passed:
        print("\n🎉 All checks passed! The analyzer is ready to use.")
        print("\nNext steps:")
        print("  1. Read QUICKSTART.md for usage instructions")
        print("  2. Analyze a SOS report: python analyzer.py /path/to/sos.tar.xz")
        print("  3. Launch dashboard: ./run_dashboard.sh")
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("  - Install dependencies: pip install -r requirements.txt")
        print("  - Check Python version: python3 --version")
        print("  - Verify all files are present")

    return all_passed


def main():
    """Run all verification checks"""
    print("=" * 60)
    print("SOS REPORT ANALYZER - INSTALLATION VERIFICATION")
    print("=" * 60)
    print()

    results = {
        'Python Version': check_python_version(),
        'Dependencies': check_dependencies(),
        'Project Structure': check_project_structure(),
        'Module Imports': check_imports(),
        'Basic Functionality': test_basic_functionality(),
    }

    all_passed = print_summary(results)

    sys.exit(0 if all_passed else 1)


if __name__ == '__main__':
    main()
