"""
Multipath Analyzer
"""
import re
from typing import List
from .base_analyzer import BaseAnalyzer, Finding


class MultipathAnalyzer(BaseAnalyzer):
    """Analyzes multipath configuration and issues"""

    def analyze(self) -> List[Finding]:
        """Perform multipath analysis"""
        self.findings = []

        self._check_multipath_status()
        self._check_path_failures()
        self._check_multipath_config()
        self._check_path_priorities()

        return self.findings

    def _check_multipath_status(self):
        """Check multipath daemon status"""
        multipath_output = self.parser.get_command_output('multipath_-ll')
        if not multipath_output:
            # Multipath might not be configured
            return

        # Check for failed paths
        failed_paths = re.findall(r'(\d+:\d+:\d+:\d+)\s+\w+\s+\w+\s+\w+\s+failed', multipath_output)
        if failed_paths:
            self.add_finding(
                severity='HIGH',
                category='Multipath',
                title='Failed multipath paths detected',
                description=f'Found {len(failed_paths)} failed paths',
                affected_resources=failed_paths,
                recommendation='Check FC/iSCSI connectivity, cables, and switch ports'
            )

        # Check for devices with only one active path (no redundancy)
        devices_one_path = re.findall(r'(\w+)\s+\(.*\)\s+dm-\d+.*\n.*active.*\n(?!.*active)', multipath_output)
        if devices_one_path:
            self.add_finding(
                severity='MEDIUM',
                category='Multipath',
                title='Multipath devices with single active path',
                description=f'Found {len(devices_one_path)} devices with only one active path (no redundancy)',
                affected_resources=devices_one_path,
                recommendation='Restore redundant paths to ensure high availability'
            )

    def _check_path_failures(self):
        """Check for path failure messages in logs"""
        messages = self.parser.get_log_file('messages')
        if not messages:
            return

        path_errors = [
            (r'multipathd.*failed', 'Multipath daemon failures'),
            (r'dm-\d+.*failed', 'Device mapper path failures'),
            (r'path.*failed', 'General path failures'),
        ]

        for pattern, error_type in path_errors:
            matches = re.findall(pattern, messages, re.IGNORECASE)
            if len(matches) > 20:  # Threshold for recurring issues
                self.add_finding(
                    severity='MEDIUM',
                    category='Multipath',
                    title=f'{error_type} detected',
                    description=f'Found {len(matches)} instances of {error_type}',
                    affected_resources=[],
                    recommendation='Check SAN connectivity and multipath configuration'
                )

    def _check_multipath_config(self):
        """Check multipath configuration"""
        multipath_conf = self.parser.find_file('multipath.conf', 'etc')
        if not multipath_conf:
            # Check if multipath is being used
            multipath_output = self.parser.get_command_output('multipath_-ll')
            if multipath_output:
                self.add_finding(
                    severity='MEDIUM',
                    category='Multipath',
                    title='Multipath running without explicit configuration',
                    description='Multipath devices detected but no /etc/multipath.conf found',
                    affected_resources=[],
                    recommendation='Create multipath.conf for explicit configuration control'
                )
            return

        config_content = self.parser.read_file(multipath_conf)

        # Check for user_friendly_names
        if 'user_friendly_names' not in config_content:
            self.add_finding(
                severity='LOW',
                category='Multipath',
                title='user_friendly_names not configured',
                description='Multipath user_friendly_names option not set',
                affected_resources=[],
                recommendation='Consider enabling user_friendly_names for easier device identification'
            )

    def _check_path_priorities(self):
        """Check path priority groups"""
        multipath_output = self.parser.get_command_output('multipath_-ll')
        if not multipath_output:
            return

        # Look for unbalanced priority groups (all paths in one group)
        if re.search(r'priority \d+\n.*priority \d+', multipath_output):
            # Has multiple priority groups - this is good
            pass
        else:
            # Might have single priority group - check if intentional
            if 'policy' in multipath_output and 'multibus' not in multipath_output:
                self.add_finding(
                    severity='INFO',
                    category='Multipath',
                    title='Single priority group configuration',
                    description='All paths appear to be in single priority group',
                    affected_resources=[],
                    recommendation='Verify this matches your intended multipath policy'
                )
