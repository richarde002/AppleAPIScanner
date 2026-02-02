# Apple API Deprecation Scanner

A comprehensive Python tool that scans Swift projects to find usage of deprecated Apple APIs. The scanner recursively examines all Swift files in a directory and identifies deprecated classes, methods, properties, and functions across various Apple frameworks.

## Features

- 🔍 **Recursive Scanning**: Automatically scans all `.swift` files in a directory and subdirectories
- 📊 **Multiple Output Formats**: Generate reports in text, HTML, or JSON format
- 🎯 **iOS Version Filtering**: Filter results to show only APIs deprecated in specific iOS versions
- 🏷️ **Framework Detection**: Identifies which Apple framework each deprecated API belongs to
- 🚦 **Severity Levels**: Categorizes deprecations by severity (error/warning/info)
- 💡 **Replacement Suggestions**: Shows recommended modern alternatives for each deprecated API
- 📈 **Statistics**: Provides summary statistics and framework breakdowns

## Detected Deprecated APIs

The scanner currently detects deprecations across major Apple frameworks:

### UIKit
- `UIWebView` → Use `WKWebView`
- `UIAlertView` → Use `UIAlertController`
- `UIActionSheet` → Use `UIAlertController`
- `UILocalNotification` → Use `UNNotificationRequest`
- Status bar methods (`setStatusBarHidden`, `setStatusBarStyle`)
- Status bar properties (`statusBarOrientation`, `statusBarFrame`)
- `automaticallyAdjustsScrollViewInsets` → Use `contentInsetAdjustmentBehavior`
- And many more...

### Foundation
- `NSURLConnection` → Use `NSURLSession`
- Various date/decimal initialization methods

### AddressBook Framework
- `ABAddressBookCreate` → Use Contacts framework
- `ABPerson` → Use `CNContact`

### GLKit
- `GLKView`, `GLKViewController` → Use Metal

### Other Frameworks
- Core Location, AVFoundation, and more

The database can be easily extended with additional deprecated APIs.

## Requirements

- Python 3.6 or later
- No external dependencies required

## Installation

Simply download the script:

```bash
curl -O https://example.com/apple_api_scanner.py
chmod +x apple_api_scanner.py
```

Or clone the repository:

```bash
git clone https://github.com/example/apple-api-scanner.git
cd apple-api-scanner
```

## Usage

### Basic Usage

Scan a single Swift file:
```bash
python apple_api_scanner.py MyViewController.swift
```

Scan an entire project directory:
```bash
python apple_api_scanner.py MyProject/
```

### Filtering by iOS Version

Show only APIs deprecated in iOS 12.0 or earlier:
```bash
python apple_api_scanner.py MyProject/ --ios-version 12.0
```

Short form:
```bash
python apple_api_scanner.py MyProject/ -v 15.0
```

### Output Formats

Generate an HTML report:
```bash
python apple_api_scanner.py MyProject/ --format html -o report.html
```

Generate a JSON report for CI/CD integration:
```bash
python apple_api_scanner.py MyProject/ --format json -o report.json
```

Save text report to file:
```bash
python apple_api_scanner.py MyProject/ -o deprecations.txt
```

### Quiet Mode

Suppress progress messages (useful for CI/CD):
```bash
python apple_api_scanner.py MyProject/ -q -o report.txt
```

### Complete Example

```bash
# Scan project, filter iOS 14.0 and earlier, generate HTML report
python apple_api_scanner.py ./MyApp \
  --ios-version 14.0 \
  --format html \
  --output deprecated_apis.html
```

## Command-Line Options

```
usage: apple_api_scanner.py [-h] [--ios-version IOS_VERSION] 
                            [--output OUTPUT] 
                            [--format {text,html,json}] 
                            [--quiet]
                            path

positional arguments:
  path                  Path to Swift file or directory to scan

optional arguments:
  -h, --help            Show this help message and exit
  --ios-version IOS_VERSION, -v IOS_VERSION
                        Show only APIs deprecated in this iOS version or earlier
  --output OUTPUT, -o OUTPUT
                        Output file (default: stdout)
  --format {text,html,json}, -f {text,html,json}
                        Output format (default: text)
  --quiet, -q           Suppress progress messages
```

## Output Examples

### Text Report

```
================================================================================
APPLE API DEPRECATION SCAN REPORT
================================================================================
Generated: 2026-01-31 01:28:44

Files scanned: 25
Total lines: 3,456
Files with deprecated APIs: 8
Deprecated API usages found: 17
================================================================================

📄 ViewControllers/MainViewController.swift
   3 deprecated API usage(s)
--------------------------------------------------------------------------------

  🔴 Line 45: UIWebView
     Type: Class
     Framework: UIKit
     Deprecated: iOS 12.0
     Replacement: WKWebView
     Code: var webView: UIWebView?

  ⚠️ Line 67: UIApplication.statusBarOrientation
     Type: Property
     Framework: UIKit
     Deprecated: iOS 13.0
     Replacement: UIWindowScene.interfaceOrientation
     Code: let orientation = UIApplication.shared.statusBarOrientation
```

### HTML Report

The HTML report includes:
- Visual severity indicators (🔴 error, ⚠️ warning, ℹ️ info)
- Color-coded items
- Statistics dashboard
- Responsive design
- Easy navigation

### JSON Report

```json
{
  "generated": "2026-01-31T01:28:44.123456",
  "statistics": {
    "files_scanned": 25,
    "total_lines": 3456,
    "deprecated_usages": 17,
    "files_with_issues": 8
  },
  "usages": [
    {
      "file_path": "ViewControllers/MainViewController.swift",
      "line_number": 45,
      "api_name": "UIWebView",
      "api_type": "class",
      "framework": "UIKit",
      "deprecated_version": "12.0",
      "replacement": "WKWebView",
      "context": "var webView: UIWebView?",
      "severity": "warning"
    }
  ]
}
```

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Check Deprecated APIs

on: [push, pull_request]

jobs:
  scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.x'
      
      - name: Scan for deprecated APIs
        run: |
          python apple_api_scanner.py . \
            --ios-version 15.0 \
            --format json \
            --output deprecated.json
      
      - name: Upload report
        uses: actions/upload-artifact@v2
        with:
          name: deprecation-report
          path: deprecated.json
```

### Exit Codes

- `0`: No deprecated APIs found
- `1`: Deprecated APIs found (useful for failing CI builds)

## Extending the Database

To add more deprecated APIs, edit the `_build_database()` method in the `AppleAPIDatabase` class:

```python
'NewDeprecatedAPI': {
    'type': 'class|method|property|function',
    'framework': 'UIKit',
    'deprecated': '15.0',
    'replacement': 'ModernAPI',
    'pattern': r'\bNewDeprecatedAPI\b'
}
```

The `pattern` field uses Python regex to match the API usage in source code.

## Limitations

- **Regex-based**: Uses pattern matching rather than full Swift AST parsing
- **Database size**: Only includes commonly used deprecated APIs (can be extended)
- **Context-awareness**: May have false positives in comments or string literals
- **Swift version**: Designed for Swift 5+ syntax

## Best Practices

1. **Run regularly**: Integrate into your CI/CD pipeline
2. **Version filtering**: Use `--ios-version` to focus on your deployment target
3. **HTML reports**: Great for team reviews and documentation
4. **JSON reports**: Perfect for automated processing and metrics tracking
5. **Incremental updates**: Scan frequently to catch deprecations early

## Migration Workflow

1. Run the scanner: `python apple_api_scanner.py MyProject/ -o report.txt`
2. Review the report and prioritize by severity
3. Start with `error` level items (oldest deprecations)
4. Use the suggested replacements as migration guides
5. Re-run the scanner to verify fixes
6. Integrate into CI to prevent new deprecated API usage

## Contributing

To add more deprecated APIs to the database:

1. Identify the deprecated API from Apple's documentation
2. Add an entry to the `_build_database()` method
3. Test the regex pattern against sample code
4. Submit a pull request

## License

MIT License - feel free to use and modify for your projects.

## Support

For issues, questions, or contributions, please visit:
- GitHub Issues: https://github.com/example/apple-api-scanner/issues
- Apple Developer Documentation: https://developer.apple.com/documentation/

## Changelog

### Version 1.0.0
- Initial release
- Support for UIKit, Foundation, AddressBook, GLKit frameworks
- Text, HTML, and JSON output formats
- iOS version filtering
- Recursive directory scanning
- Severity classification
