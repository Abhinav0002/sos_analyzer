"""
Ceph Storage Analyzer
Analyzes Ceph cluster health, OSD status, PG issues, and related storage problems
"""
import re
from typing import List, Dict
from .base_analyzer import BaseAnalyzer, Finding


class CephAnalyzer(BaseAnalyzer):
    """Analyzes Ceph storage cluster issues"""

    def _get_ceph_command(self, command_name: str) -> str:
        """
        Get Ceph command output from various possible locations.
        SOS reports may organize Ceph commands in different directories:
        - sos_commands/ceph/
        - sos_commands/ceph_mon/
        - sos_commands/ceph_osd/
        - sos_commands/ceph_mgr/
        - sos_commands/ceph_common/
        """
        # Try standard location first
        output = self.parser.get_command_output(command_name)
        if output:
            return output

        # Try component-specific directories
        ceph_dirs = ['ceph_mon', 'ceph_osd', 'ceph_mgr', 'ceph_common', 'ceph_rgw', 'ceph']
        for ceph_dir in ceph_dirs:
            file_path = self.parser.find_file(command_name, f'sos_commands/{ceph_dir}')
            if file_path:
                content = self.parser.read_file(file_path)
                if content:
                    return content

        return None

    def analyze(self) -> List[Finding]:
        """Perform Ceph analysis"""
        self.findings = []

        self._check_ceph_health()
        self._check_osd_status()
        self._check_pg_issues()
        self._check_mon_status()
        self._check_storage_pools()
        self._check_ceph_logs()
        self._check_ceph_configuration()
        self._check_cluster_capacity()

        return self.findings

    def _check_ceph_health(self):
        """Check overall Ceph cluster health"""
        # Try multiple sources for Ceph health
        health_outputs = []

        # Check 'ceph health detail' - try both locations
        health_detail = self._get_ceph_command('ceph_health_detail')
        if health_detail:
            health_outputs.append(('ceph health detail', health_detail))

        # Check 'ceph status' or 'ceph -s'
        ceph_status = self._get_ceph_command('ceph_-s') or self._get_ceph_command('ceph_status')
        if ceph_status:
            health_outputs.append(('ceph status', ceph_status))

        for cmd_name, output in health_outputs:
            # Check for specific OSD_DOWN warnings in health detail
            if 'OSD_DOWN' in output or re.search(r'\d+\s+osds?\s+down', output, re.IGNORECASE):
                # Extract OSD numbers that are down
                down_osds = re.findall(r'osd\.(\d+)[^\n]*(?:is )?down', output, re.IGNORECASE)
                if down_osds:
                    self.add_finding(
                        severity='CRITICAL',
                        category='Ceph-OSD',
                        title='OSDs are down',
                        description=f'Found {len(down_osds)} OSD(s) in down state',
                        affected_resources=[f'osd.{osd}' for osd in down_osds],
                        recommendation='Investigate why OSDs are down and bring them back online',
                        raw_data={'down_osds': down_osds}
                    )

            # Check for degraded PGs
            degraded_match = re.search(r'(\d+)\s+pgs?\s+degraded', output, re.IGNORECASE)
            if degraded_match:
                count = int(degraded_match.group(1))
                if count > 0:
                    severity = 'CRITICAL' if count > 100 else 'HIGH'
                    self.add_finding(
                        severity=severity,
                        category='Ceph-PG',
                        title='Degraded placement groups',
                        description=f'Found {count} degraded PGs in the cluster',
                        affected_resources=['placement-groups'],
                        recommendation='Check OSD status and cluster health, wait for recovery to complete',
                        raw_data={'degraded_pg_count': count}
                    )

            # Check for undersized PGs
            undersized_match = re.search(r'(\d+)\s+pgs?\s+undersized', output, re.IGNORECASE)
            if undersized_match:
                count = int(undersized_match.group(1))
                if count > 0:
                    severity = 'HIGH' if count > 10 else 'MEDIUM'
                    self.add_finding(
                        severity=severity,
                        category='Ceph-PG',
                        title='Undersized placement groups',
                        description=f'Found {count} undersized PGs (not enough replicas)',
                        affected_resources=['placement-groups'],
                        recommendation='Check for down OSDs and ensure sufficient OSDs are available',
                        raw_data={'undersized_pg_count': count}
                    )

            # Check for HEALTH_ERR
            if re.search(r'HEALTH_ERR', output, re.IGNORECASE):
                errors = re.findall(r'(.*(?:error|err|failed|down).*)', output, re.IGNORECASE)
                self.add_finding(
                    severity='CRITICAL',
                    category='Ceph',
                    title='Ceph cluster in HEALTH_ERR state',
                    description=f'Cluster health is in ERROR state. Found {len(errors)} error conditions.',
                    affected_resources=['ceph-cluster'],
                    recommendation='Review "ceph health detail" output and address critical issues immediately',
                    raw_data={'errors': errors[:10], 'source': cmd_name}
                )

            # Check for HEALTH_WARN
            elif re.search(r'HEALTH_WARN', output, re.IGNORECASE):
                # Only add generic warning if specific issues weren't already caught
                self.add_finding(
                    severity='MEDIUM',
                    category='Ceph',
                    title='Ceph cluster has warnings',
                    description='Cluster health is in HEALTH_WARN state',
                    affected_resources=['ceph-cluster'],
                    recommendation='Review "ceph health detail" for specific warnings',
                    raw_data={'source': cmd_name}
                )

            # Check for slow requests
            slow_req = re.search(r'(\d+)\s+slow\s+requests', output, re.IGNORECASE)
            if slow_req:
                count = int(slow_req.group(1))
                severity = 'CRITICAL' if count > 100 else 'HIGH' if count > 10 else 'MEDIUM'
                self.add_finding(
                    severity=severity,
                    category='Ceph',
                    title='Slow requests detected in Ceph cluster',
                    description=f'Found {count} slow requests in the cluster',
                    affected_resources=['ceph-cluster'],
                    recommendation='Check OSD performance, network latency, and disk I/O',
                    raw_data={'slow_request_count': count}
                )

    def _check_osd_status(self):
        """Check OSD (Object Storage Daemon) status"""
        # Check 'ceph osd tree'
        osd_tree = self._get_ceph_command('ceph_osd_tree')
        if osd_tree:
            # Find down OSDs
            down_osds = re.findall(r'osd\.(\d+)\s+down', osd_tree, re.IGNORECASE)
            if down_osds:
                # Only add if not already reported by health check
                existing = [f for f in self.findings if 'osd' in f.title.lower() and 'down' in f.title.lower()]
                if not existing:
                    self.add_finding(
                        severity='CRITICAL',
                        category='Ceph-OSD',
                        title='OSDs are down',
                        description=f'Found {len(down_osds)} OSD(s) in down state',
                        affected_resources=[f'osd.{osd}' for osd in down_osds],
                        recommendation='Investigate why OSDs are down and bring them back online',
                        raw_data={'down_osds': down_osds}
                    )

            # Find out OSDs
            out_osds = re.findall(r'osd\.(\d+)\s+.*\s+out', osd_tree, re.IGNORECASE)
            if out_osds:
                self.add_finding(
                    severity='HIGH',
                    category='Ceph-OSD',
                    title='OSDs are out of cluster',
                    description=f'Found {len(out_osds)} OSD(s) marked as out',
                    affected_resources=[f'osd.{osd}' for osd in out_osds],
                    recommendation='Check if OSDs should be marked back in or if replacement is needed',
                    raw_data={'out_osds': out_osds}
                )

        # Check 'ceph osd df' - parse tabular format
        osd_df = self._get_ceph_command('ceph_osd_df')
        if osd_df:
            # Parse each line for OSD status and usage
            # Format: ID  CLASS  WEIGHT   REWEIGHT  SIZE    RAW USE  DATA     OMAP     META     AVAIL   %USE  VAR   PGS  STATUS
            for line in osd_df.split('\n'):
                # Skip header and summary lines
                if re.match(r'^\s*\d+\s+', line):
                    parts = line.split()
                    if len(parts) >= 12:
                        try:
                            osd_id = parts[0]
                            usage_str = parts[10]  # %USE column
                            status = parts[-1] if len(parts) > 12 else 'up'

                            usage_float = float(usage_str)

                            # Check for down OSD in df output
                            if status == 'down' and usage_float == 0:
                                # Already reported in health check, skip
                                continue

                            # Check usage thresholds
                            if usage_float >= 90:
                                self.add_finding(
                                    severity='CRITICAL',
                                    category='Ceph-OSD',
                                    title=f'OSD nearly full',
                                    description=f'osd.{osd_id} is {usage_float}% full',
                                    affected_resources=[f'osd.{osd_id}'],
                                    recommendation='Add more storage capacity or rebalance data',
                                    raw_data={'osd_id': osd_id, 'usage_percent': usage_float}
                                )
                            elif usage_float >= 75:
                                self.add_finding(
                                    severity='HIGH',
                                    category='Ceph-OSD',
                                    title=f'OSD high usage',
                                    description=f'osd.{osd_id} is {usage_float}% full',
                                    affected_resources=[f'osd.{osd_id}'],
                                    recommendation='Monitor capacity and plan for expansion',
                                    raw_data={'osd_id': osd_id, 'usage_percent': usage_float}
                                )
                        except (ValueError, IndexError):
                            # Skip lines that don't match expected format
                            continue

    def _check_pg_issues(self):
        """Check Placement Group (PG) status"""
        # Check 'ceph pg dump' or 'ceph pg stat'
        pg_dump = self._get_ceph_command('ceph_pg_dump') or self._get_ceph_command('ceph_pg_stat')

        if pg_dump:
            # Check for degraded PGs
            degraded = re.search(r'(\d+)\s+(?:pgs?\s+)?degraded', pg_dump, re.IGNORECASE)
            if degraded:
                count = int(degraded.group(1))
                if count > 0:
                    severity = 'CRITICAL' if count > 100 else 'HIGH'
                    self.add_finding(
                        severity=severity,
                        category='Ceph-PG',
                        title='Degraded placement groups',
                        description=f'Found {count} degraded PGs in the cluster',
                        affected_resources=['placement-groups'],
                        recommendation='Check OSD status and cluster health, wait for recovery to complete',
                        raw_data={'degraded_pg_count': count}
                    )

            # Check for stuck/inactive PGs
            stuck_patterns = [
                (r'(\d+)\s+(?:pgs?\s+)?stuck\s+unclean', 'stuck unclean'),
                (r'(\d+)\s+(?:pgs?\s+)?stuck\s+inactive', 'stuck inactive'),
                (r'(\d+)\s+(?:pgs?\s+)?stuck\s+stale', 'stuck stale'),
                (r'(\d+)\s+(?:pgs?\s+)?peering', 'peering'),
            ]

            for pattern, pg_type in stuck_patterns:
                match = re.search(pattern, pg_dump, re.IGNORECASE)
                if match:
                    count = int(match.group(1))
                    if count > 0:
                        self.add_finding(
                            severity='CRITICAL',
                            category='Ceph-PG',
                            title=f'Placement groups {pg_type}',
                            description=f'Found {count} PGs in {pg_type} state',
                            affected_resources=['placement-groups'],
                            recommendation=f'Investigate {pg_type} PGs, may need manual intervention',
                            raw_data={'pg_type': pg_type, 'count': count}
                        )

            # Check for incomplete PGs
            incomplete = re.search(r'(\d+)\s+(?:pgs?\s+)?incomplete', pg_dump, re.IGNORECASE)
            if incomplete:
                count = int(incomplete.group(1))
                if count > 0:
                    self.add_finding(
                        severity='CRITICAL',
                        category='Ceph-PG',
                        title='Incomplete placement groups',
                        description=f'Found {count} incomplete PGs - data may be unavailable',
                        affected_resources=['placement-groups'],
                        recommendation='Critical: Check OSD availability and logs immediately',
                        raw_data={'incomplete_pg_count': count}
                    )

    def _check_mon_status(self):
        """Check Monitor (MON) status"""
        # Check 'ceph mon stat' or within 'ceph -s'
        mon_stat = self._get_ceph_command('ceph_mon_stat')
        ceph_status = self._get_ceph_command('ceph_-s') or self._get_ceph_command('ceph_status')

        output = mon_stat or ceph_status
        if output:
            # Check quorum
            quorum_match = re.search(r'(\d+)\s+mons?\s+.*quorum', output, re.IGNORECASE)
            if quorum_match:
                quorum_size = int(quorum_match.group(1))
                if quorum_size < 3:
                    severity = 'HIGH' if quorum_size == 2 else 'CRITICAL'
                    self.add_finding(
                        severity=severity,
                        category='Ceph-MON',
                        title='Monitor quorum size below recommended',
                        description=f'Only {quorum_size} monitor(s) in quorum. Recommended: 3 or more',
                        affected_resources=['ceph-monitors'],
                        recommendation='Add more monitors for high availability (odd number: 3, 5, or 7)',
                        raw_data={'quorum_size': quorum_size}
                    )

            # Check for out-of-quorum monitors
            out_quorum = re.findall(r'mon\.(\w+)\s+.*out\s+of\s+quorum', output, re.IGNORECASE)
            if out_quorum:
                self.add_finding(
                    severity='CRITICAL',
                    category='Ceph-MON',
                    title='Monitors out of quorum',
                    description=f'Found {len(out_quorum)} monitor(s) out of quorum',
                    affected_resources=[f'mon.{mon}' for mon in out_quorum],
                    recommendation='Investigate why monitors are out of quorum and restore them',
                    raw_data={'out_of_quorum_mons': out_quorum}
                )

    def _check_storage_pools(self):
        """Check Ceph storage pool status"""
        # Check 'ceph df' for pool utilization
        ceph_df = self._get_ceph_command('ceph_df')

        if ceph_df:
            # Parse pool usage
            pool_lines = re.findall(r'(\S+)\s+\d+\s+[\d\.]+[KMGT]?\s+[\d\.]+%\s+([\d\.]+)%', ceph_df)
            for pool_name, usage in pool_lines:
                usage_float = float(usage)
                if usage_float >= 85:
                    self.add_finding(
                        severity='CRITICAL',
                        category='Ceph-Pool',
                        title=f'Storage pool nearly full',
                        description=f'Pool "{pool_name}" is {usage}% full',
                        affected_resources=[pool_name],
                        recommendation='Expand pool capacity or clean up unused data',
                        raw_data={'pool': pool_name, 'usage_percent': usage_float}
                    )
                elif usage_float >= 70:
                    self.add_finding(
                        severity='HIGH',
                        category='Ceph-Pool',
                        title=f'Storage pool high usage',
                        description=f'Pool "{pool_name}" is {usage}% full',
                        affected_resources=[pool_name],
                        recommendation='Monitor usage and plan for capacity expansion',
                        raw_data={'pool': pool_name, 'usage_percent': usage_float}
                    )

    def _check_ceph_logs(self):
        """Check Ceph logs for errors"""
        # Check common Ceph log locations
        log_patterns = [
            'ceph.log',
            'ceph-mon*.log',
            'ceph-osd*.log',
            'ceph-mds*.log',
        ]

        error_keywords = [
            (r'failed to encode', 'Encoding failure'),
            (r'failed assert', 'Assertion failure'),
            (r'Segmentation fault', 'Segmentation fault'),
            (r'OSD::.*suicide', 'OSD suicide'),
            (r'heartbeat.*failed', 'Heartbeat failure'),
            (r'slow request', 'Slow request'),
        ]

        for log_pattern in log_patterns:
            log_files = self.parser.find_files(log_pattern, 'var/log/ceph')

            for log_file in log_files:
                content = self.parser.read_file(log_file)
                if not content:
                    continue

                for pattern, error_type in error_keywords:
                    matches = re.findall(pattern, content, re.IGNORECASE)
                    if matches and len(matches) > 5:  # Only report if significant number
                        severity = 'CRITICAL' if 'suicide' in pattern or 'Segmentation' in pattern else 'HIGH'
                        self.add_finding(
                            severity=severity,
                            category='Ceph-Logs',
                            title=f'{error_type} in Ceph logs',
                            description=f'Found {len(matches)} instances of "{error_type}" in {log_file.name}',
                            affected_resources=[log_file.name],
                            recommendation=f'Review {log_file.name} for details and root cause',
                            raw_data={'error_count': len(matches), 'log_file': str(log_file)}
                        )

    def _check_ceph_configuration(self):
        """Check Ceph configuration for common issues"""
        # Check ceph.conf
        ceph_conf = self.parser.find_file('ceph.conf', 'etc/ceph')

        if ceph_conf:
            content = self.parser.read_file(ceph_conf)
            if content:
                # Check for deprecated options
                deprecated = [
                    (r'filestore', 'FileStore is deprecated, use BlueStore'),
                    (r'osd\s+journal\s+size\s*=\s*(\d+)', 'Journal sizing (deprecated with BlueStore)'),
                ]

                for pattern, warning in deprecated:
                    if re.search(pattern, content, re.IGNORECASE):
                        self.add_finding(
                            severity='MEDIUM',
                            category='Ceph-Config',
                            title='Deprecated configuration detected',
                            description=warning,
                            affected_resources=['ceph.conf'],
                            recommendation='Review and update configuration to use current best practices',
                            raw_data={'config_file': str(ceph_conf)}
                        )

    def _check_cluster_capacity(self):
        """Check overall cluster capacity and utilization"""
        ceph_df = self._get_ceph_command('ceph_df')

        if ceph_df:
            # Check total cluster usage
            total_match = re.search(r'RAW\s+USED.*\s+([\d\.]+)%', ceph_df, re.IGNORECASE)
            if total_match:
                usage = float(total_match.group(1))
                if usage >= 80:
                    self.add_finding(
                        severity='CRITICAL',
                        category='Ceph-Capacity',
                        title='Cluster capacity critical',
                        description=f'Cluster is {usage}% full',
                        affected_resources=['ceph-cluster'],
                        recommendation='Add storage capacity immediately to prevent cluster full condition',
                        raw_data={'cluster_usage_percent': usage}
                    )
                elif usage >= 70:
                    self.add_finding(
                        severity='HIGH',
                        category='Ceph-Capacity',
                        title='Cluster capacity warning',
                        description=f'Cluster is {usage}% full',
                        affected_resources=['ceph-cluster'],
                        recommendation='Plan for capacity expansion',
                        raw_data={'cluster_usage_percent': usage}
                    )
