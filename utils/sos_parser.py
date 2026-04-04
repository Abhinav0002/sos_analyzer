"""
SOS Report Parser - Extracts and parses content from SOS reports
"""
import os
import tarfile
import gzip
import re
from pathlib import Path
from typing import Dict, List, Optional


def _safe_extract_filter(member, path):
    """
    Custom tarfile extraction filter that skips special files and fixes permissions.
    This is needed for Python 3.14+ which has stricter security defaults.
    We only need regular files and directories from SOS reports.
    Also ensures files are readable since some SOS reports have restrictive permissions.
    """
    # Skip special files (FIFOs, device nodes, etc.)
    if member.isfile() or member.isdir():
        # Make files readable - add read permissions for user
        if member.isfile():
            member.mode |= 0o400  # Ensure user read permission
        elif member.isdir():
            member.mode |= 0o500  # Ensure user read+execute for directories
        return member
    # Return None to skip this member silently
    return None


class SOSParser:
    """Parser for SOS report archives"""

    def __init__(self, sos_path: str):
        self.sos_path = Path(sos_path)
        self.extracted_path = None
        self.hostname = None

    def extract(self, extract_dir: str = None) -> Path:
        """Extract SOS report if it's an archive"""
        if extract_dir is None:
            # Use project directory for extraction
            project_root = Path(__file__).parent.parent
            extract_dir = project_root / "sos_extracted"

        extract_path = Path(extract_dir)
        extract_path.mkdir(parents=True, exist_ok=True)

        if self.sos_path.is_dir():
            self.extracted_path = self.sos_path
        elif self.sos_path.suffix in ['.gz', '.xz', '.bz2'] or '.tar' in self.sos_path.name:
            # Extract tar archive with custom filter to skip special files
            # This is safe for SOS reports as we only need regular files and directories
            try:
                if self.sos_path.suffix == '.gz':
                    with tarfile.open(self.sos_path, 'r:gz') as tar:
                        tar.extractall(extract_path, filter=_safe_extract_filter)
                elif self.sos_path.suffix == '.xz':
                    with tarfile.open(self.sos_path, 'r:xz') as tar:
                        tar.extractall(extract_path, filter=_safe_extract_filter)
                else:
                    with tarfile.open(self.sos_path, 'r') as tar:
                        tar.extractall(extract_path, filter=_safe_extract_filter)
            except TypeError:
                # Fallback for Python < 3.12 which doesn't have filter parameter
                if self.sos_path.suffix == '.gz':
                    with tarfile.open(self.sos_path, 'r:gz') as tar:
                        tar.extractall(extract_path)
                elif self.sos_path.suffix == '.xz':
                    with tarfile.open(self.sos_path, 'r:xz') as tar:
                        tar.extractall(extract_path)
                else:
                    with tarfile.open(self.sos_path, 'r') as tar:
                        tar.extractall(extract_path)

            # Find extracted directory
            extracted_dirs = [d for d in extract_path.iterdir() if d.is_dir()]
            if extracted_dirs:
                self.extracted_path = extracted_dirs[0]
                # Fix permissions on all extracted files
                self._fix_permissions(self.extracted_path)
        else:
            raise ValueError(f"Unsupported SOS report format: {self.sos_path}")

        self._detect_hostname()
        return self.extracted_path

    def _fix_permissions(self, path: Path):
        """
        Recursively fix permissions on extracted files to ensure they're readable.
        Some SOS reports have restrictive permissions that prevent analysis.
        """
        try:
            # Fix directory permissions (need read + execute)
            if path.is_dir():
                try:
                    path.chmod(0o755)
                except:
                    pass
                # Recursively fix subdirectories and files
                for item in path.iterdir():
                    self._fix_permissions(item)
            # Fix file permissions (need read)
            elif path.is_file():
                try:
                    path.chmod(0o644)
                except:
                    pass
        except Exception:
            # Silently skip files we can't fix (shouldn't happen but just in case)
            pass

    def _detect_hostname(self):
        """Detect hostname from SOS report"""
        hostname_file = self.find_file('hostname')
        if hostname_file:
            content = self.read_file(hostname_file)
            self.hostname = content.strip() if content else "unknown"
        else:
            # Try to get from directory name
            if self.extracted_path:
                self.hostname = self.extracted_path.name.replace('sosreport-', '').split('-')[0]

    def find_file(self, pattern: str, relative_path: str = "") -> Optional[Path]:
        """Find a file in the SOS report by pattern"""
        if not self.extracted_path:
            return None

        search_path = self.extracted_path / relative_path if relative_path else self.extracted_path

        # First try exact match
        for path in search_path.rglob(pattern):
            if path.is_file():
                return path

        # Then try pattern match
        for path in search_path.rglob(f"*{pattern}*"):
            if path.is_file():
                return path

        return None

    def find_files(self, pattern: str, relative_path: str = "") -> List[Path]:
        """Find multiple files matching pattern"""
        if not self.extracted_path:
            return []

        search_path = self.extracted_path / relative_path if relative_path else self.extracted_path
        return [p for p in search_path.rglob(f"*{pattern}*") if p.is_file()]

    def read_file(self, file_path: Path) -> Optional[str]:
        """Read content from a file"""
        try:
            return file_path.read_text(errors='ignore')
        except PermissionError:
            # Try to fix permissions and retry
            try:
                file_path.chmod(0o644)
                return file_path.read_text(errors='ignore')
            except Exception as e:
                print(f"Permission error reading {file_path}: {e}")
                return None
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            return None

    def read_lines(self, file_path: Path) -> List[str]:
        """Read file as lines"""
        content = self.read_file(file_path)
        return content.splitlines() if content else []

    def get_command_output(self, command_name: str) -> Optional[str]:
        """Get output of a command from sos_commands directory"""
        cmd_file = self.find_file(command_name, "sos_commands")
        if cmd_file:
            return self.read_file(cmd_file)
        return None

    def get_log_file(self, log_name: str) -> Optional[str]:
        """Get content of a log file"""
        # Try different common log locations
        for base_path in ['var/log', 'var/log/messages', 'var/log/syslog']:
            log_file = self.find_file(log_name, base_path)
            if log_file:
                return self.read_file(log_file)
        return None
