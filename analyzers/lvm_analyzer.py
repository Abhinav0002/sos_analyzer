"""
LVM (Logical Volume Manager) Analyzer
"""
import re
from typing import List
from .base_analyzer import BaseAnalyzer, Finding


class LVMAnalyzer(BaseAnalyzer):
    """Analyzes LVM issues"""

    def analyze(self) -> List[Finding]:
        """Perform LVM analysis"""
        self.findings = []

        self._check_lvm_errors()
        self._check_pv_status()
        self._check_vg_status()
        self._check_lv_status()
        self._check_thin_pools()

        return self.findings

    def _check_lvm_errors(self):
        """Check for LVM errors in logs"""
        messages = self.parser.get_log_file('messages')
        if not messages:
            return

        lvm_errors = [
            (r'LVM.*error', 'LVM errors'),
            (r'device-mapper.*error', 'Device mapper errors'),
            (r'(dm-\d+).*I/O error', 'DM device I/O errors'),
        ]

        for pattern, error_type in lvm_errors:
            matches = re.findall(pattern, messages, re.IGNORECASE)
            if matches:
                self.add_finding(
                    severity='HIGH',
                    category='LVM',
                    title=f'{error_type} detected',
                    description=f'Found {len(matches)} {error_type} in system logs',
                    affected_resources=[],
                    recommendation='Check LVM configuration and underlying storage',
                    raw_data={'error_count': len(matches)}
                )

    def _check_pv_status(self):
        """Check Physical Volume status"""
        pvs_output = self.parser.get_command_output('pvs')
        if not pvs_output:
            return

        for line in pvs_output.splitlines()[1:]:  # Skip header
            parts = line.split()
            if len(parts) >= 1:
                pv_name = parts[0]

                # Check for missing PVs
                if 'unknown' in line.lower() or 'missing' in line.lower():
                    self.add_finding(
                        severity='CRITICAL',
                        category='LVM',
                        title='Missing Physical Volume',
                        description=f'Physical Volume {pv_name} is missing or unavailable',
                        affected_resources=[pv_name],
                        recommendation='Restore PV or remove from VG if permanently lost'
                    )

    def _check_vg_status(self):
        """Check Volume Group status"""
        vgs_output = self.parser.get_command_output('vgs')
        if not vgs_output:
            return

        for line in vgs_output.splitlines()[1:]:
            parts = line.split()
            if len(parts) >= 7:
                vg_name = parts[0]

                # Check for partial VGs
                if 'partial' in line.lower():
                    self.add_finding(
                        severity='CRITICAL',
                        category='LVM',
                        title='Partial Volume Group',
                        description=f'Volume Group {vg_name} is in partial state',
                        affected_resources=[vg_name],
                        recommendation='Check for missing PVs, restore or repair VG'
                    )

                # Check VG free space
                try:
                    vg_free_pct = parts[6].rstrip('%')
                    if vg_free_pct.replace('.', '').isdigit():
                        free_pct = float(vg_free_pct)
                        if free_pct < 10:
                            severity = 'HIGH' if free_pct >= 5 else 'CRITICAL'
                            self.add_finding(
                                severity=severity,
                                category='LVM',
                                title='Low VG free space',
                                description=f'Volume Group {vg_name} has only {free_pct}% free space',
                                affected_resources=[vg_name],
                                recommendation='Extend VG by adding PVs or free up space'
                            )
                except (ValueError, IndexError):
                    pass

    def _check_lv_status(self):
        """Check Logical Volume status"""
        lvs_output = self.parser.get_command_output('lvs')
        if not lvs_output:
            return

        for line in lvs_output.splitlines()[1:]:
            parts = line.split()
            if len(parts) >= 2:
                lv_name = parts[0]
                vg_name = parts[1]
                lv_path = f'{vg_name}/{lv_name}'

                # Check for inactive LVs
                if len(parts) >= 3 and parts[2] not in ['active', 'a', '-wi-a']:
                    if 'active' not in parts[2]:
                        self.add_finding(
                            severity='HIGH',
                            category='LVM',
                            title='Inactive Logical Volume',
                            description=f'Logical Volume {lv_path} is not active',
                            affected_resources=[lv_path],
                            recommendation='Activate LV with lvchange -ay'
                        )

    def _check_thin_pools(self):
        """Check thin pool usage"""
        lvs_output = self.parser.get_command_output('lvs')
        if not lvs_output:
            return

        for line in lvs_output.splitlines()[1:]:
            if 'thin' in line.lower():
                parts = line.split()
                if len(parts) >= 5:
                    lv_name = parts[0]
                    vg_name = parts[1]

                    # Try to parse data usage (format varies)
                    for part in parts:
                        if '%' in part:
                            try:
                                usage = float(part.rstrip('%'))
                                if usage >= 90:
                                    severity = 'HIGH' if usage < 95 else 'CRITICAL'
                                    self.add_finding(
                                        severity=severity,
                                        category='LVM',
                                        title='Thin pool near capacity',
                                        description=f'Thin pool {vg_name}/{lv_name} is {usage}% full',
                                        affected_resources=[f'{vg_name}/{lv_name}'],
                                        recommendation='Extend thin pool to prevent out-of-space condition'
                                    )
                            except ValueError:
                                pass
