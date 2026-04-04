"""
Disk and Block Device Analyzer
"""
import re
from typing import List
from .base_analyzer import BaseAnalyzer, Finding


class DiskAnalyzer(BaseAnalyzer):
    """Analyzes disk and block device issues"""

    def analyze(self) -> List[Finding]:
        """Perform disk analysis"""
        self.findings = []

        self._check_disk_errors()
        self._check_disk_health()
        self._check_disk_capacity()
        self._check_io_errors()
        self._check_disk_timeouts()

        return self.findings

    def _check_disk_errors(self):
        """Check for disk errors in dmesg and logs"""
        # Check dmesg
        dmesg = self.parser.get_command_output('dmesg')
        if dmesg:
            error_patterns = [
                (r'(sd[a-z]+).*I/O error', 'I/O Error detected'),
                (r'(sd[a-z]+).*Medium Error', 'Medium Error detected'),
                (r'(sd[a-z]+).*sense key', 'SCSI sense error'),
                (r'Buffer I/O error on device ([a-z0-9]+)', 'Buffer I/O error'),
                (r'(sd[a-z]+).*rejecting I/O', 'Device rejecting I/O'),
            ]

            for pattern, error_type in error_patterns:
                matches = re.findall(pattern, dmesg, re.IGNORECASE)
                if matches:
                    devices = list(set(matches))
                    self.add_finding(
                        severity='CRITICAL',
                        category='Disk',
                        title=f'{error_type} on disk devices',
                        description=f'Found {len(matches)} instances of {error_type}',
                        affected_resources=devices,
                        recommendation='Check disk health with smartctl, consider replacing disk',
                        raw_data={'error_count': len(matches), 'devices': devices}
                    )

    def _check_disk_health(self):
        """Check SMART status if available"""
        smartctl_files = self.parser.find_files('smartctl')

        for smart_file in smartctl_files:
            content = self.parser.read_file(smart_file)
            if not content:
                continue

            device_match = re.search(r'/dev/([a-z0-9]+)', smart_file.name)
            device = device_match.group(1) if device_match else 'unknown'

            # Check SMART health
            if 'SMART overall-health self-assessment test result: FAILED' in content:
                self.add_finding(
                    severity='CRITICAL',
                    category='Disk',
                    title=f'SMART health check FAILED',
                    description=f'Device {device} has failed SMART health assessment',
                    affected_resources=[device],
                    recommendation='Replace disk immediately and restore data from backup'
                )

            # Check for reallocated sectors
            realloc_match = re.search(r'Reallocated_Sector_Ct.*\s+(\d+)$', content, re.MULTILINE)
            if realloc_match:
                count = int(realloc_match.group(1))
                if count > 0:
                    severity = 'HIGH' if count < 10 else 'CRITICAL'
                    self.add_finding(
                        severity=severity,
                        category='Disk',
                        title=f'Reallocated sectors detected',
                        description=f'Device {device} has {count} reallocated sectors',
                        affected_resources=[device],
                        recommendation='Monitor disk closely, plan for replacement',
                        raw_data={'reallocated_sectors': count}
                    )

            # Check pending sectors
            pending_match = re.search(r'Current_Pending_Sector.*\s+(\d+)$', content, re.MULTILINE)
            if pending_match:
                count = int(pending_match.group(1))
                if count > 0:
                    self.add_finding(
                        severity='HIGH',
                        category='Disk',
                        title=f'Pending sectors detected',
                        description=f'Device {device} has {count} pending sectors',
                        affected_resources=[device],
                        recommendation='Run extended SMART test, consider disk replacement'
                    )

    def _check_disk_capacity(self):
        """Check disk space usage"""
        df_output = self.parser.get_command_output('df')
        if not df_output:
            return

        for line in df_output.splitlines()[1:]:  # Skip header
            parts = line.split()
            if len(parts) >= 5:
                try:
                    usage = parts[4].rstrip('%')
                    if usage.isdigit():
                        usage_pct = int(usage)
                        filesystem = parts[0]
                        mount = parts[5] if len(parts) > 5 else 'unknown'

                        if usage_pct >= 95:
                            self.add_finding(
                                severity='CRITICAL',
                                category='Disk',
                                title='Filesystem critically full',
                                description=f'{filesystem} mounted on {mount} is {usage_pct}% full',
                                affected_resources=[filesystem, mount],
                                recommendation='Free up space immediately or extend filesystem'
                            )
                        elif usage_pct >= 90:
                            self.add_finding(
                                severity='HIGH',
                                category='Disk',
                                title='Filesystem nearly full',
                                description=f'{filesystem} mounted on {mount} is {usage_pct}% full',
                                affected_resources=[filesystem, mount],
                                recommendation='Plan to free up space or extend filesystem'
                            )
                except (ValueError, IndexError):
                    continue

    def _check_io_errors(self):
        """Check for I/O errors in messages log"""
        messages = self.parser.get_log_file('messages')
        if not messages:
            return

        io_error_patterns = [
            r'error.*(?:reading|writing).*block',
            r'I/O error.*device',
            r'lost page write',
        ]

        for pattern in io_error_patterns:
            matches = re.findall(pattern, messages, re.IGNORECASE)
            if len(matches) > 10:  # Threshold
                self.add_finding(
                    severity='HIGH',
                    category='Disk',
                    title='Multiple I/O errors detected',
                    description=f'Found {len(matches)} I/O errors in system logs',
                    affected_resources=[],
                    recommendation='Check disk health and system logs for details'
                )
                break

    def _check_disk_timeouts(self):
        """Check for command timeouts"""
        dmesg = self.parser.get_command_output('dmesg')
        if not dmesg:
            return

        timeout_matches = re.findall(r'(sd[a-z]+).*command timeout', dmesg, re.IGNORECASE)
        if timeout_matches:
            devices = list(set(timeout_matches))
            self.add_finding(
                severity='HIGH',
                category='Disk',
                title='Disk command timeouts detected',
                description=f'Found {len(timeout_matches)} timeout events',
                affected_resources=devices,
                recommendation='Check HBA, cables, and disk health'
            )
