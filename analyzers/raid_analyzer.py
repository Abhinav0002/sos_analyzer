"""
RAID Analyzer (MD RAID)
"""
import re
from typing import List
from .base_analyzer import BaseAnalyzer, Finding


class RAIDAnalyzer(BaseAnalyzer):
    """Analyzes software RAID (MD) issues"""

    def analyze(self) -> List[Finding]:
        """Perform RAID analysis"""
        self.findings = []

        self._check_mdstat()
        self._check_raid_errors()
        self._check_degraded_arrays()

        return self.findings

    def _check_mdstat(self):
        """Check /proc/mdstat for RAID status"""
        mdstat_file = self.parser.find_file('mdstat', 'proc')
        if not mdstat_file:
            return

        mdstat = self.parser.read_file(mdstat_file)
        if not mdstat or 'md' not in mdstat:
            return  # No RAID arrays

        # Check for degraded arrays
        degraded_matches = re.findall(r'(md\d+)\s*:.*\[(\d+)/(\d+)\]', mdstat)
        for array, total, active in degraded_matches:
            if int(active) < int(total):
                missing = int(total) - int(active)
                self.add_finding(
                    severity='CRITICAL',
                    category='RAID',
                    title=f'Degraded RAID array {array}',
                    description=f'Array {array} has {missing} missing device(s) ({active}/{total} active)',
                    affected_resources=[array],
                    recommendation='Add replacement disk and rebuild array immediately'
                )

        # Check for failed devices
        failed_matches = re.findall(r'(md\d+).*\(F\)', mdstat)
        if failed_matches:
            self.add_finding(
                severity='HIGH',
                category='RAID',
                title='Failed devices in RAID arrays',
                description=f'Found failed devices in arrays: {", ".join(set(failed_matches))}',
                affected_resources=list(set(failed_matches)),
                recommendation='Remove failed devices and add replacements'
            )

        # Check for resync/recovery in progress
        if 'resync' in mdstat.lower() or 'recovery' in mdstat.lower():
            resync_info = re.search(r'(md\d+).*\[(=*>.*\.+)\].*(\d+\.\d+%)', mdstat)
            if resync_info:
                array = resync_info.group(1)
                progress = resync_info.group(3)
                self.add_finding(
                    severity='INFO',
                    category='RAID',
                    title=f'RAID array {array} rebuilding',
                    description=f'Array {array} is rebuilding/resyncing ({progress} complete)',
                    affected_resources=[array],
                    recommendation='Monitor rebuild progress, avoid heavy I/O during rebuild'
                )

    def _check_raid_errors(self):
        """Check for RAID errors in logs"""
        messages = self.parser.get_log_file('messages')
        if not messages:
            return

        raid_errors = [
            (r'md.*error', 'MD RAID errors'),
            (r'md.*fail', 'MD RAID failures'),
            (r'md.*removed.*from array', 'Device removal from array'),
        ]

        for pattern, error_type in raid_errors:
            matches = re.findall(pattern, messages, re.IGNORECASE)
            if matches:
                self.add_finding(
                    severity='HIGH',
                    category='RAID',
                    title=f'{error_type} detected',
                    description=f'Found {len(matches)} instances of {error_type}',
                    affected_resources=[],
                    recommendation='Check RAID array status and underlying disk health',
                    raw_data={'error_count': len(matches)}
                )

    def _check_degraded_arrays(self):
        """Check for degraded array messages in dmesg"""
        dmesg = self.parser.get_command_output('dmesg')
        if not dmesg:
            return

        if re.search(r'md.*degraded', dmesg, re.IGNORECASE):
            self.add_finding(
                severity='CRITICAL',
                category='RAID',
                title='RAID array degradation detected',
                description='Degraded RAID array detected in kernel messages',
                affected_resources=[],
                recommendation='Check /proc/mdstat and replace failed disks'
            )
