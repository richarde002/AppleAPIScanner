# Quick Start Guide - Apple API Scanner

## Installation

```bash
# Make the script executable
chmod +x apple_api_scanner.py
```

## Common Commands

### Scan Your Project
```bash
# Scan entire project directory
python apple_api_scanner.py /path/to/YourProject

# Scan with iOS version filter
python apple_api_scanner.py YourProject/ -v 15.0

# Generate HTML report
python apple_api_scanner.py YourProject/ -f html -o report.html

# Generate JSON for automation
python apple_api_scanner.py YourProject/ -f json -o report.json
```

## Example Output

```
================================================================================
APPLE API DEPRECATION SCAN REPORT
================================================================================
Generated: 2026-01-31 01:28:44

Files scanned: 4
Total lines: 182
Files with deprecated APIs: 3
Deprecated API usages found: 17
================================================================================

📄 ViewControllers/MainViewController.swift
   9 deprecated API usage(s)
--------------------------------------------------------------------------------

  🔴 Line 7: UIWebView
     Type: Class
     Framework: UIKit
     Deprecated: iOS 12.0
     Replacement: WKWebView
     Code: var webView: UIWebView?
```

## Severity Levels

- 🔴 **ERROR**: APIs deprecated in iOS 10.0 or earlier (very old)
- ⚠️ **WARNING**: APIs deprecated in iOS 10.1-13.0 (moderately old)
- ℹ️ **INFO**: APIs deprecated in iOS 13.1+ (recent)

## Common Deprecated APIs Found

| Deprecated API | iOS Version | Replacement |
|---------------|-------------|-------------|
| UIWebView | 12.0 | WKWebView |
| UIAlertView | 9.0 | UIAlertController |
| UIActionSheet | 8.3 | UIAlertController |
| NSURLConnection | 9.0 | NSURLSession |
| UILocalNotification | 10.0 | UNNotificationRequest |
| AddressBook Framework | 9.0 | Contacts Framework |
| GLKit | 12.0 | Metal |

## Integration with Xcode

1. Run the scanner on your project
2. Review the HTML or text report
3. Fix deprecations starting with 🔴 ERROR items
4. Re-run to verify fixes

## CI/CD Quick Setup

Add to your GitHub Actions workflow:

```yaml
- name: Check Deprecated APIs
  run: |
    python apple_api_scanner.py . -v 15.0 -f json -o deprecated.json
    # This will exit with code 1 if deprecated APIs are found
```

## Tips

✅ **DO**: Run regularly during development
✅ **DO**: Start with the oldest deprecations first
✅ **DO**: Use HTML format for team reviews
✅ **DO**: Filter by your minimum iOS version

❌ **DON'T**: Ignore 🔴 ERROR level items
❌ **DON'T**: Wait until app submission to check
❌ **DON'T**: Skip testing after replacing deprecated APIs

## Getting Help

Run with `-h` for all options:
```bash
python apple_api_scanner.py -h
```
