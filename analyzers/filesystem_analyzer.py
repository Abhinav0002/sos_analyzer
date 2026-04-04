"""
Filesystem Analyzer
"""
import re
from typing import List
from .base_analyzer import BaseAnalyzer, Finding


class FilesystemAnalyzer(BaseAnalyzer):
    """Analyzes filesystem issues"""

    def analyze(self) -> List[Finding]:
        """Perform filesystem analysis"""
        self.findings = []

        self._check_mount_issues()
        self._check_filesystem_errors()
        self._check_nfs_issues()
        self._check_inode_usage()
        self._check_xfs_issues()
        self._check_ext_issues()

        return self.findings

    def _check_mount_issues(self):
        """Check for mount point issues"""
        mount_output = self.parser.get_command_output('mount')
        fstab = self.parser.find_file('fstab', 'etc')

        if not mount_output or not fstab:
            return

        # Parse fstab
        fstab_content = self.parser.read_file(fstab)
        fstab_mounts = set()

        for line in fstab_content.splitlines():
            line = line.strip()
            if line and not line.startswith('#'):
                parts = line.split()
                if len(parts) >= 2:
                    fstab_mounts.add(parts[1])  # mount point

        # Parse current mounts
        current_mounts = set()
        for line in mount_output.splitlines():
            parts = line.split()
            if len(parts) >= 3:
                current_mounts.add(parts[2])

        # Find missing mounts
        missing_mounts = fstab_mounts - current_mounts
        # Exclude pseudo filesystems
        missing_mounts = {m for m in missing_mounts if not m.startswith(('/proc', '/sys', '/dev', 'swap'))}

        if missing_mounts:
            self.add_finding(
                severity='HIGH',
                category='Filesystem',
                title='Filesystems in fstab not mounted',
                description=f'Found {len(missing_mounts)} filesystems defined in fstab but not mounted',
                affected_resources=list(missing_mounts),
                recommendation='Check why filesystems are not mounted, verify fstab entries'
            )

    def _check_filesystem_errors(self):
        """Check for filesystem errors in logs"""
        messages = self.parser.get_log_file('messages')
        if not messages:
            return

        error_patterns = [
            (r'(XFS.*error)', 'XFS errors'),
            (r'(EXT[34]-fs.*error)', 'EXT filesystem errors'),
            (r'(remount.*read-only)', 'Filesystem remounted read-only'),
            (r'(corruption.*detected)', 'Filesystem corruption'),
        ]

        for pattern, error_type in error_patterns:
            matches = re.findall(pattern, messages, re.IGNORECASE)
            if matches:
                self.add_finding(
                    severity='CRITICAL',
                    category='Filesystem',
                    title=f'{error_type} detected',
                    description=f'Found {len(matches)} instances of {error_type} in logs',
                    affected_resources=[],
                    recommendation='Run filesystem check (fsck/xfs_repair) from rescue mode',
                    raw_data={'error_count': len(matches)}
                )

    def _check_nfs_issues(self):
        """Check for NFS-related issues"""
        messages = self.parser.get_log_file('messages')
        if not messages:
            return

        nfs_issues = [
            (r'NFS.*server.*not responding', 'NFS server not responding'),
            (r'NFS.*timeout', 'NFS timeout'),
            (r'NFS.*connection.*refused', 'NFS connection refused'),
        ]

        for pattern, issue_type in nfs_issues:
            matches = re.findall(pattern, messages, re.IGNORECASE)
            if matches:
                self.add_finding(
                    severity='HIGH',
                    category='Filesystem',
                    title=f'{issue_type}',
                    description=f'Found {len(matches)} NFS issues in logs',
                    affected_resources=[],
                    recommendation='Check NFS server status, network connectivity, and firewall rules'
                )

    def _check_inode_usage(self):
        """Check inode usage"""
        df_i = self.parser.get_command_output('df_-i')
        if not df_i:
            return

        for line in df_i.splitlines()[1:]:  # Skip header
            parts = line.split()
            if len(parts) >= 5:
                try:
                    usage = parts[4].rstrip('%')
                    if usage.isdigit():
                        usage_pct = int(usage)
                        filesystem = parts[0]
                        mount = parts[5] if len(parts) > 5 else 'unknown'

                        if usage_pct >= 90:
                            self.add_finding(
                                severity='HIGH',
                                category='Filesystem',
                                title='High inode usage',
                                description=f'{filesystem} on {mount} has {usage_pct}% inodes used',
                                affected_resources=[filesystem, mount],
                                recommendation='Find and remove unnecessary files or extend filesystem'
                            )
                except (ValueError, IndexError):
                    continue

    def _check_xfs_issues(self):
        """Check for XFS-specific issues"""
        dmesg = self.parser.get_command_output('dmesg')
        if not dmesg:
            return

        xfs_patterns = [
            (r'XFS.*metadata.*corruption', 'XFS metadata corruption'),
            (r'XFS.*log.*recovery', 'XFS log recovery'),
            (r'XFS.*shutting down', 'XFS shutdown'),
        ]

        for pattern, issue in xfs_patterns:
            if re.search(pattern, dmesg, re.IGNORECASE):
                self.add_finding(
                    severity='CRITICAL',
                    category='Filesystem',
                    title=f'{issue} detected',
                    description=f'XFS filesystem issue found in kernel messages',
                    affected_resources=[],
                    recommendation='Run xfs_repair from rescue mode, restore from backup if needed'
                )

    def _check_ext_issues(self):
        """Check for EXT filesystem issues"""
        dmesg = self.parser.get_command_output('dmesg')
        if not dmesg:
            return

        if re.search(r'EXT[34]-fs.*Remounting filesystem read-only', dmesg):
            self.add_finding(
                severity='CRITICAL',
                category='Filesystem',
                title='EXT filesystem errors detected',
                description='Filesystem remounted read-only due to errors',
                affected_resources=[],
                recommendation='Boot into rescue mode and run fsck'
            )
