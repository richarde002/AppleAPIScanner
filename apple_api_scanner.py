#!/usr/bin/env python3
"""
Apple API Deprecation Scanner

This script scans Swift files for usage of deprecated Apple APIs by analyzing
method calls, property accesses, class instantiations, and imports.

Usage:
    python apple_api_scanner.py <path> [options]
    
Examples:
    python apple_api_scanner.py MyProject/
    python apple_api_scanner.py MyProject/ --ios-version 15.0
    python apple_api_scanner.py MyFile.swift -v 16.0 -o report.html
"""

import re
import os
import argparse
import json
import sys
from pathlib import Path
from typing import List, Dict, Set, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class DeprecatedAPIUsage:
    """Represents usage of a deprecated Apple API."""
    file_path: str
    line_number: int
    api_name: str
    api_type: str  # 'class', 'method', 'property', 'function', 'enum'
    framework: str
    deprecated_version: Optional[str]
    replacement: Optional[str]
    context: str  # The actual line of code
    severity: str  # 'warning', 'error', 'info'


class AppleAPIDatabase:
    """
    Database of known deprecated Apple APIs.
    
    In a production environment, this would be loaded from a comprehensive database.
    This implementation includes common examples and patterns.
    """
    
    def __init__(self):
        self.deprecated_apis = self._build_database()
    
    def _build_database(self) -> Dict[str, Dict]:
        """
        Build a database of deprecated APIs.
        
        Format: {
            'api_identifier': {
                'type': 'class|method|property|function',
                'framework': 'UIKit|Foundation|etc',
                'deprecated': 'iOS version',
                'replacement': 'recommended alternative',
                'pattern': 'regex pattern to match usage'
            }
        }
        """
        return {
            # UIKit Deprecations
            'UIWebView': {
                'type': 'class',
                'framework': 'UIKit',
                'deprecated': '12.0',
                'replacement': 'WKWebView',
                'pattern': r'\bUIWebView\b'
            },
            'UIApplication.statusBarOrientation': {
                'type': 'property',
                'framework': 'UIKit',
                'deprecated': '13.0',
                'replacement': 'UIWindowScene.interfaceOrientation',
                'pattern': r'\.statusBarOrientation\b'
            },
            'UIApplication.statusBarFrame': {
                'type': 'property',
                'framework': 'UIKit',
                'deprecated': '13.0',
                'replacement': 'UIWindowScene.statusBarManager.statusBarFrame',
                'pattern': r'\.statusBarFrame\b'
            },
            'UIApplication.setStatusBarHidden': {
                'type': 'method',
                'framework': 'UIKit',
                'deprecated': '9.0',
                'replacement': 'prefersStatusBarHidden',
                'pattern': r'\.setStatusBarHidden\s*\('
            },
            'UIApplication.setStatusBarStyle': {
                'type': 'method',
                'framework': 'UIKit',
                'deprecated': '9.0',
                'replacement': 'preferredStatusBarStyle',
                'pattern': r'\.setStatusBarStyle\s*\('
            },
            'UIAlertView': {
                'type': 'class',
                'framework': 'UIKit',
                'deprecated': '9.0',
                'replacement': 'UIAlertController',
                'pattern': r'\bUIAlertView\b'
            },
            'UIActionSheet': {
                'type': 'class',
                'framework': 'UIKit',
                'deprecated': '8.3',
                'replacement': 'UIAlertController',
                'pattern': r'\bUIActionSheet\b'
            },
            'UIImagePickerController.allowsEditing': {
                'type': 'property',
                'framework': 'UIKit',
                'deprecated': '3.1',
                'replacement': 'allowsImageEditing',
                'pattern': r'\.allowsEditing\b'
            },
            'UIScreen.applicationFrame': {
                'type': 'property',
                'framework': 'UIKit',
                'deprecated': '9.0',
                'replacement': 'UIScreen.bounds',
                'pattern': r'\.applicationFrame\b'
            },
            'UIViewController.automaticallyAdjustsScrollViewInsets': {
                'type': 'property',
                'framework': 'UIKit',
                'deprecated': '11.0',
                'replacement': 'UIScrollView.contentInsetAdjustmentBehavior',
                'pattern': r'\.automaticallyAdjustsScrollViewInsets\b'
            },
            'UITableViewCell.accessoryAction': {
                'type': 'property',
                'framework': 'UIKit',
                'deprecated': '3.0',
                'replacement': 'UITableViewDelegate methods',
                'pattern': r'\.accessoryAction\b'
            },
            'UIImagePickerController.allowsImageEditing': {
                'type': 'property',
                'framework': 'UIKit',
                'deprecated': '3.1',
                'replacement': 'allowsEditing',
                'pattern': r'\.allowsImageEditing\b'
            },
            
            # Foundation Deprecations
            'NSURLConnection': {
                'type': 'class',
                'framework': 'Foundation',
                'deprecated': '9.0',
                'replacement': 'NSURLSession',
                'pattern': r'\bNSURLConnection\b'
            },
            'Date.init(timeIntervalSinceReferenceDate:)': {
                'type': 'method',
                'framework': 'Foundation',
                'deprecated': 'various',
                'replacement': 'Use modern Date APIs',
                'pattern': r'Date\s*\(\s*timeIntervalSinceReferenceDate\s*:'
            },
            'NSDecimalNumber.init(mantissa:exponent:isNegative:)': {
                'type': 'method',
                'framework': 'Foundation',
                'deprecated': '4.0',
                'replacement': 'init(decimal:)',
                'pattern': r'NSDecimalNumber\s*\(\s*mantissa\s*:'
            },
            
            # CoreLocation Deprecations
            'CLLocationManager.allowsBackgroundLocationUpdates': {
                'type': 'property',
                'framework': 'CoreLocation',
                'deprecated': 'none',
                'replacement': 'Set in Info.plist',
                'pattern': r'\.allowsBackgroundLocationUpdates\b'
            },
            
            # AVFoundation Deprecations
            'AVAudioSession.setActive(_:options:)': {
                'type': 'method',
                'framework': 'AVFoundation',
                'deprecated': 'various',
                'replacement': 'setActive(_:options:)',
                'pattern': r'\.setActive\s*\(\s*[^,)]+\s*,\s*options\s*:'
            },
            
            # AddressBook (entire framework deprecated)
            'ABAddressBookCreate': {
                'type': 'function',
                'framework': 'AddressBook',
                'deprecated': '9.0',
                'replacement': 'Contacts framework',
                'pattern': r'\bABAddressBookCreate\b'
            },
            'ABPerson': {
                'type': 'class',
                'framework': 'AddressBook',
                'deprecated': '9.0',
                'replacement': 'CNContact',
                'pattern': r'\bABPerson\b'
            },
            
            # OpenGLES (deprecated in iOS 12)
            'GLKView': {
                'type': 'class',
                'framework': 'GLKit',
                'deprecated': '12.0',
                'replacement': 'Metal',
                'pattern': r'\bGLKView\b'
            },
            'GLKViewController': {
                'type': 'class',
                'framework': 'GLKit',
                'deprecated': '12.0',
                'replacement': 'Metal',
                'pattern': r'\bGLKViewController\b'
            },
            
            # UserNotifications
            'UIApplication.registerUserNotificationSettings': {
                'type': 'method',
                'framework': 'UIKit',
                'deprecated': '10.0',
                'replacement': 'UNUserNotificationCenter',
                'pattern': r'\.registerUserNotificationSettings\s*\('
            },
            'UILocalNotification': {
                'type': 'class',
                'framework': 'UIKit',
                'deprecated': '10.0',
                'replacement': 'UNNotificationRequest',
                'pattern': r'\bUILocalNotification\b'
            },
            
            # Property List Serialization
            'PropertyListSerialization.propertyList(from:options:format:)': {
                'type': 'method',
                'framework': 'Foundation',
                'deprecated': 'none',
                'replacement': 'Modern Swift APIs',
                'pattern': r'PropertyListSerialization\.propertyList\s*\('
            },
        }
    
    def search_for_usage(self, line: str, line_number: int, file_path: str) -> List[DeprecatedAPIUsage]:
        """Search a line of code for deprecated API usage."""
        usages = []
        
        for api_id, api_info in self.deprecated_apis.items():
            pattern = api_info['pattern']
            if re.search(pattern, line):
                # Determine severity based on deprecation version
                severity = self._determine_severity(api_info.get('deprecated'))
                
                usage = DeprecatedAPIUsage(
                    file_path=file_path,
                    line_number=line_number,
                    api_name=api_id,
                    api_type=api_info['type'],
                    framework=api_info['framework'],
                    deprecated_version=api_info.get('deprecated'),
                    replacement=api_info.get('replacement'),
                    context=line.strip(),
                    severity=severity
                )
                usages.append(usage)
        
        return usages
    
    def _determine_severity(self, deprecated_version: Optional[str]) -> str:
        """Determine severity based on how old the deprecation is."""
        if not deprecated_version or deprecated_version == 'none':
            return 'info'
        
        try:
            version = float(deprecated_version)
            if version <= 10.0:
                return 'error'  # Very old deprecation
            elif version <= 13.0:
                return 'warning'
            else:
                return 'info'
        except:
            return 'warning'


class SwiftFileScanner:
    """Scanner for Swift files to find deprecated API usage."""
    
    def __init__(self, api_database: AppleAPIDatabase, target_ios_version: Optional[str] = None):
        self.api_database = api_database
        self.target_ios_version = target_ios_version
        self.stats = {
            'files_scanned': 0,
            'total_lines': 0,
            'deprecated_usages': 0,
            'files_with_issues': set()
        }
    
    def scan_path(self, path: str) -> List[DeprecatedAPIUsage]:
        """
        Scan a file or directory for deprecated API usage.
        
        Args:
            path: Path to a file or directory
            
        Returns:
            List of DeprecatedAPIUsage objects
        """
        path_obj = Path(path)
        
        if path_obj.is_file():
            return self._scan_file(str(path_obj))
        elif path_obj.is_dir():
            return self._scan_directory(path_obj)
        else:
            print(f"Error: {path} is not a valid file or directory", file=sys.stderr)
            return []
    
    def _scan_directory(self, directory: Path) -> List[DeprecatedAPIUsage]:
        """Recursively scan a directory for Swift files."""
        all_usages = []
        
        # Recursively find all .swift files
        swift_files = list(directory.rglob('*.swift'))
        
        print(f"Found {len(swift_files)} Swift file(s) to scan...")
        
        for swift_file in swift_files:
            usages = self._scan_file(str(swift_file))
            all_usages.extend(usages)
        
        return all_usages
    
    def _scan_file(self, filepath: str) -> List[DeprecatedAPIUsage]:
        """Scan a single Swift file for deprecated API usage."""
        usages = []
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            self.stats['files_scanned'] += 1
            self.stats['total_lines'] += len(lines)
            
            for line_num, line in enumerate(lines, start=1):
                # Skip comments and empty lines
                stripped = line.strip()
                if not stripped or stripped.startswith('//') or stripped.startswith('/*'):
                    continue
                
                # Search for deprecated API usage
                line_usages = self.api_database.search_for_usage(line, line_num, filepath)
                
                # Filter by iOS version if specified
                if self.target_ios_version:
                    line_usages = [u for u in line_usages if self._should_include(u)]
                
                if line_usages:
                    usages.extend(line_usages)
                    self.stats['files_with_issues'].add(filepath)
            
        except Exception as e:
            print(f"Error scanning {filepath}: {e}", file=sys.stderr)
        
        return usages
    
    def _should_include(self, usage: DeprecatedAPIUsage) -> bool:
        """Determine if usage should be included based on target iOS version."""
        if not usage.deprecated_version or usage.deprecated_version == 'none':
            return True
        
        try:
            target_version = float(self.target_ios_version)
            deprecated_version = float(usage.deprecated_version)
            return deprecated_version <= target_version
        except:
            return True
    
    def get_stats(self) -> Dict:
        """Get scanning statistics."""
        return {
            'files_scanned': self.stats['files_scanned'],
            'total_lines': self.stats['total_lines'],
            'deprecated_usages': self.stats['deprecated_usages'],
            'files_with_issues': len(self.stats['files_with_issues'])
        }


class ReportGenerator:
    """Generate reports in various formats."""
    
    @staticmethod
    def generate_text_report(usages: List[DeprecatedAPIUsage], stats: Dict) -> str:
        """Generate a plain text report."""
        lines = []
        lines.append("=" * 80)
        lines.append("APPLE API DEPRECATION SCAN REPORT")
        lines.append("=" * 80)
        lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")
        lines.append(f"Files scanned: {stats['files_scanned']}")
        lines.append(f"Total lines: {stats['total_lines']}")
        lines.append(f"Files with deprecated APIs: {stats['files_with_issues']}")
        lines.append(f"Deprecated API usages found: {len(usages)}")
        lines.append("=" * 80)
        lines.append("")
        
        if not usages:
            lines.append("✓ No deprecated Apple APIs found!")
            return '\n'.join(lines)
        
        # Group by file
        by_file = {}
        for usage in usages:
            if usage.file_path not in by_file:
                by_file[usage.file_path] = []
            by_file[usage.file_path].append(usage)
        
        # Sort files by number of issues
        sorted_files = sorted(by_file.items(), key=lambda x: len(x[1]), reverse=True)
        
        for file_path, file_usages in sorted_files:
            lines.append(f"\n📄 {file_path}")
            lines.append(f"   {len(file_usages)} deprecated API usage(s)")
            lines.append("-" * 80)
            
            for usage in sorted(file_usages, key=lambda x: x.line_number):
                severity_icon = {
                    'error': '🔴',
                    'warning': '⚠️',
                    'info': 'ℹ️'
                }.get(usage.severity, '•')
                
                lines.append(f"\n  {severity_icon} Line {usage.line_number}: {usage.api_name}")
                lines.append(f"     Type: {usage.api_type.capitalize()}")
                lines.append(f"     Framework: {usage.framework}")
                if usage.deprecated_version:
                    lines.append(f"     Deprecated: iOS {usage.deprecated_version}")
                if usage.replacement:
                    lines.append(f"     Replacement: {usage.replacement}")
                lines.append(f"     Code: {usage.context}")
        
        lines.append("\n" + "=" * 80)
        lines.append("\nSUMMARY BY FRAMEWORK:")
        lines.append("-" * 80)
        
        # Group by framework
        by_framework = {}
        for usage in usages:
            framework = usage.framework
            if framework not in by_framework:
                by_framework[framework] = []
            by_framework[framework].append(usage)
        
        for framework, fw_usages in sorted(by_framework.items(), key=lambda x: len(x[1]), reverse=True):
            lines.append(f"  {framework}: {len(fw_usages)} usage(s)")
        
        lines.append("\n" + "=" * 80)
        
        return '\n'.join(lines)
    
    @staticmethod
    def generate_html_report(usages: List[DeprecatedAPIUsage], stats: Dict) -> str:
        """Generate an HTML report."""
        html = """<!DOCTYPE html>
<html>
<head>
    <title>Apple API Deprecation Report</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background: #f5f5f5;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            border-bottom: 3px solid #007AFF;
            padding-bottom: 10px;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }
        .stat-card {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 6px;
            border-left: 4px solid #007AFF;
        }
        .stat-value {
            font-size: 32px;
            font-weight: bold;
            color: #007AFF;
        }
        .stat-label {
            color: #666;
            font-size: 14px;
            margin-top: 5px;
        }
        .file-section {
            margin: 30px 0;
            border: 1px solid #ddd;
            border-radius: 6px;
            overflow: hidden;
        }
        .file-header {
            background: #f8f9fa;
            padding: 15px;
            border-bottom: 1px solid #ddd;
            font-weight: bold;
        }
        .usage-item {
            padding: 15px;
            border-bottom: 1px solid #eee;
        }
        .usage-item:last-child {
            border-bottom: none;
        }
        .severity-error { border-left: 4px solid #dc3545; }
        .severity-warning { border-left: 4px solid #ffc107; }
        .severity-info { border-left: 4px solid #17a2b8; }
        .api-name {
            font-size: 16px;
            font-weight: bold;
            color: #333;
            margin-bottom: 8px;
        }
        .api-details {
            font-size: 14px;
            color: #666;
            margin: 4px 0;
        }
        .code-context {
            background: #f8f9fa;
            padding: 10px;
            border-radius: 4px;
            font-family: 'Monaco', 'Courier New', monospace;
            font-size: 13px;
            margin-top: 8px;
            overflow-x: auto;
        }
        .badge {
            display: inline-block;
            padding: 3px 8px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: bold;
            margin-right: 5px;
        }
        .badge-error { background: #dc3545; color: white; }
        .badge-warning { background: #ffc107; color: #333; }
        .badge-info { background: #17a2b8; color: white; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔍 Apple API Deprecation Report</h1>
        <p>Generated: """ + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + """</p>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-value">""" + str(stats['files_scanned']) + """</div>
                <div class="stat-label">Files Scanned</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">""" + str(len(usages)) + """</div>
                <div class="stat-label">Deprecated APIs Found</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">""" + str(stats['files_with_issues']) + """</div>
                <div class="stat-label">Files with Issues</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">""" + str(stats['total_lines']) + """</div>
                <div class="stat-label">Total Lines</div>
            </div>
        </div>
"""
        
        if not usages:
            html += """
        <div style="text-align: center; padding: 40px; color: #28a745; font-size: 20px;">
            ✓ No deprecated Apple APIs found!
        </div>
"""
        else:
            # Group by file
            by_file = {}
            for usage in usages:
                if usage.file_path not in by_file:
                    by_file[usage.file_path] = []
                by_file[usage.file_path].append(usage)
            
            for file_path, file_usages in sorted(by_file.items()):
                html += f"""
        <div class="file-section">
            <div class="file-header">
                📄 {file_path} <span style="color: #999;">({len(file_usages)} issue{'s' if len(file_usages) != 1 else ''})</span>
            </div>
"""
                for usage in sorted(file_usages, key=lambda x: x.line_number):
                    badge_class = f"badge-{usage.severity}"
                    severity_class = f"severity-{usage.severity}"
                    
                    html += f"""
            <div class="usage-item {severity_class}">
                <div class="api-name">
                    <span class="badge {badge_class}">{usage.severity.upper()}</span>
                    {usage.api_name}
                </div>
                <div class="api-details">📍 Line {usage.line_number} | Type: {usage.api_type.capitalize()} | Framework: {usage.framework}</div>
"""
                    if usage.deprecated_version:
                        html += f"""                <div class="api-details">⚠️ Deprecated: iOS {usage.deprecated_version}</div>
"""
                    if usage.replacement:
                        html += f"""                <div class="api-details">💡 Replacement: {usage.replacement}</div>
"""
                    html += f"""                <div class="code-context">{usage.context}</div>
            </div>
"""
                html += """        </div>
"""
        
        html += """
    </div>
</body>
</html>
"""
        return html
    
    @staticmethod
    def generate_json_report(usages: List[DeprecatedAPIUsage], stats: Dict) -> str:
        """Generate a JSON report."""
        report = {
            'generated': datetime.now().isoformat(),
            'statistics': stats,
            'usages': [asdict(usage) for usage in usages]
        }
        return json.dumps(report, indent=2)


def main():
    parser = argparse.ArgumentParser(
        description='Scan Swift files for deprecated Apple APIs',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s MyProject/
  %(prog)s MyProject/ --ios-version 15.0
  %(prog)s MyFile.swift -v 16.0 -o report.html --format html
  %(prog)s . --format json -o deprecated_apis.json
        """
    )
    
    parser.add_argument('path', help='Path to Swift file or directory to scan')
    parser.add_argument(
        '--ios-version', '-v',
        help='Show only APIs deprecated in this iOS version or earlier',
        default=None
    )
    parser.add_argument(
        '--output', '-o',
        help='Output file (default: stdout)',
        default=None
    )
    parser.add_argument(
        '--format', '-f',
        choices=['text', 'html', 'json'],
        default='text',
        help='Output format (default: text)'
    )
    parser.add_argument(
        '--quiet', '-q',
        action='store_true',
        help='Suppress progress messages'
    )
    
    args = parser.parse_args()
    
    # Initialize database and scanner
    api_db = AppleAPIDatabase()
    scanner = SwiftFileScanner(api_db, args.ios_version)
    
    # Scan for deprecated APIs
    if not args.quiet:
        print(f"Scanning: {args.path}")
        if args.ios_version:
            print(f"Filtering: iOS {args.ios_version} and earlier")
        print()
    
    usages = scanner.scan_path(args.path)
    stats = scanner.get_stats()
    stats['deprecated_usages'] = len(usages)
    
    # Generate report
    if args.format == 'html':
        report = ReportGenerator.generate_html_report(usages, stats)
    elif args.format == 'json':
        report = ReportGenerator.generate_json_report(usages, stats)
    else:
        report = ReportGenerator.generate_text_report(usages, stats)
    
    # Output report
    if args.output:
        with open(args.output, 'w') as f:
            f.write(report)
        if not args.quiet:
            print(f"\nReport saved to: {args.output}")
    else:
        print(report)
    
    # Exit with error code if deprecated APIs found
    sys.exit(1 if usages else 0)


if __name__ == '__main__':
    main()
