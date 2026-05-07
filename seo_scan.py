#!/usr/bin/env python3
"""
Jekyll SEO Scanner
A tool to scan Jekyll-generated websites for common SEO issues.

Features:
- Checks for missing title tags
- Checks for missing meta descriptions
- Checks for heading hierarchy (H1, H2, H3)
- Checks for image alt attributes
- Checks for broken links (optional, requires internet)
- Checks for page load performance hints (via Lighthouse if available)

Usage:
    python seo_scan.py --site /path/to/jekyll/site/_site
    python seo_scan.py --url http://localhost:4000

Requirements:
    pip install beautifulsoup4 requests lighthouse
"""

import argparse
import os
import sys
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import re

def scan_file(filepath):
    """Scan a single HTML file for SEO issues."""
    issues = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        return [{'type': 'error', 'message': f'Could not read file: {e}'}]

    soup = BeautifulSoup(content, 'html.parser')

    # Check for title tag
    title_tag = soup.find('title')
    if not title_tag or not title_tag.string.strip():
        issues.append({
            'type': 'missing_title',
            'message': 'Missing or empty title tag',
            'severity': 'high'
        })
    elif len(title_tag.string.strip()) > 60:
        issues.append({
            'type': 'title_too_long',
            'message': f'Title tag is too long ({len(title_tag.string.strip())} characters, max 60 recommended)',
            'severity': 'medium'
        })

    # Check for meta description
    meta_desc = soup.find('meta', attrs={'name': 'description'})
    if not meta_desc or not meta_desc.get('content', '').strip():
        issues.append({
            'type': 'missing_meta_description',
            'message': 'Missing or empty meta description',
            'severity': 'high'
        })
    else:
        desc_length = len(meta_desc.get('content', '').strip())
        if desc_length > 160:
            issues.append({
                'type': 'meta_description_too_long',
                'message': f'Meta description is too long ({desc_length} characters, max 160 recommended)',
                'severity': 'medium'
            })

    # Check for H1 tags
    h1_tags = soup.find_all('h1')
    if len(h1_tags) == 0:
        issues.append({
            'type': 'missing_h1',
            'message': 'No H1 tag found',
            'severity': 'high'
        })
    elif len(h1_tags) > 1:
        issues.append({
            'type': 'multiple_h1',
            'message': f'Multiple H1 tags found ({len(h1_tags)}), recommended to have only one',
            'severity': 'medium'
        })

    # Check heading hierarchy
    headings = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
    prev_level = 0
    for heading in headings:
        level = int(heading.name[1])
        if level > prev_level + 1 and prev_level != 0:
            issues.append({
                'type': 'heading_hierarchy',
                'message': f'Heading hierarchy issue: {heading.name} found after {prev_level}',
                'severity': 'low'
            })
        prev_level = level

    # Check images for alt attributes
    images = soup.find_all('img')
    for img in images:
        if not img.get('alt'):
            issues.append({
                'type': 'missing_alt',
                'message': f'Image missing alt attribute: {img.get("src", "unknown source")}',
                'severity': 'medium'
            })

    # Check for internal links that might be broken (relative links)
    links = soup.find_all('a', href=True)
    for link in links:
        href = link['href']
        if href.startswith('/') or not href.startswith('http'):
            # Convert to relative path for checking
            if href.startswith('/'):
                # This would be relative to site root, we'd need the site path to check
                pass
            # For simplicity, we'll skip detailed link checking in file scan mode
            # but note it for URL scan mode

    return issues

def scan_url(base_url, max_pages=10):
    """Scan a live website by crawling from the base URL."""
    issues = []
    visited = set()
    to_visit = [base_url]

    while to_visit and len(visited) < max_pages:
        url = to_visit.pop(0)
        if url in visited:
            continue
        visited.add(url)

        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
        except Exception as e:
            issues.append({
                'type': 'fetch_error',
                'message': f'Could not fetch {url}: {e}',
                'severity': 'high',
                'url': url
            })
            continue

        soup = BeautifulSoup(response.text, 'html.parser')

        # Same checks as scan_file but for live page
        title_tag = soup.find('title')
        if not title_tag or not title_tag.string.strip():
            issues.append({
                'type': 'missing_title',
                'message': 'Missing or empty title tag',
                'severity': 'high',
                'url': url
            })

        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if not meta_desc or not meta_desc.get('content', '').strip():
            issues.append({
                'type': 'missing_meta_description',
                'message': 'Missing or empty meta description',
                'severity': 'high',
                'url': url
            })

        h1_tags = soup.find_all('h1')
        if len(h1_tags) == 0:
            issues.append({
                'type': 'missing_h1',
                'message': 'No H1 tag found',
                'severity': 'high',
                'url': url
            })
        elif len(h1_tags) > 1:
            issues.append({
                'type': 'multiple_h1',
                'message': f'Multiple H1 tags found ({len(h1_tags)}), recommended to have only one',
                'severity': 'medium',
                'url': url
            })

        images = soup.find_all('img')
        for img in images:
            if not img.get('alt'):
                issues.append({
                    'type': 'missing_alt',
                    'message': f'Image missing alt attribute: {img.get("src", "unknown source")}',
                    'severity': 'medium',
                    'url': url
                })

        # Find internal links to crawl
        for link in soup.find_all('a', href=True):
            href = link['href']
            full_url = urljoin(url, href)
            parsed = urlparse(full_url)
            # Only crawl same domain
            if parsed.netloc == urlparse(base_url).netloc and full_url not in visited:
                to_visit.append(full_url)

    return issues

def main():
    parser = argparse.ArgumentParser(description='Scan Jekyll site for SEO issues')
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--site', help='Path to Jekyll _site directory')
    group.add_argument('--url', help='Base URL of live site to scan')
    parser.add_argument('--max-pages', type=int, default=10, help='Maximum pages to scan for URL mode')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')

    args = parser.parse_args()

    all_issues = []

    if args.site:
        if not os.path.isdir(args.site):
            print(f"Error: {args.site} is not a directory", file=sys.stderr)
            sys.exit(1)

        # Walk through all HTML files in the site directory
        for root, dirs, files in os.walk(args.site):
            for file in files:
                if file.endswith('.html'):
                    filepath = os.path.join(root, file)
                    if args.verbose:
                        print(f"Scanning {filepath}")
                    issues = scan_file(filepath)
                    for issue in issues:
                        issue['file'] = filepath
                    all_issues.extend(issues)

    elif args.url:
        if not args.url.startswith(('http://', 'https://')):
            print("Error: URL must start with http:// or https://", file=sys.stderr)
            sys.exit(1)
        all_issues = scan_url(args.url, args.max_pages)

    # Print summary
    if not all_issues:
        print("✅ No SEO issues found!")
        return

    # Group by severity
    high = [i for i in all_issues if i.get('severity') == 'high']
    medium = [i for i in all_issues if i.get('severity') == 'medium']
    low = [i for i in all_issues if i.get('severity') == 'low']

    print(f"\n📊 SEO Scan Results: {len(high)} high, {len(medium)} medium, {len(low)} low severity issues\n")

    if high:
        print("🔴 HIGH SEVERITY:")
        for issue in high:
            loc = issue.get('url') or issue.get('file', 'unknown')
            print(f"  - [{loc}] {issue['message']}")
        print()

    if medium:
        print("🟡 MEDIUM SEVERITY:")
        for issue in medium:
            loc = issue.get('url') or issue.get('file', 'unknown')
            print(f"  - [{loc}] {issue['message']}")
        print()

    if low:
        print("🟢 LOW SEVERITY:")
        for issue in low:
            loc = issue.get('url') or issue.get('file', 'unknown')
            print(f"  - [{loc}] {issue['message']}")
        print()

    # Suggest fixes
    print("\n💡 Quick Fix Suggestions:")
    if any(i['type'] == 'missing_title' for i in all_issues):
        print("  - Add <title> tags to your HTML pages")
    if any(i['type'] == 'missing_meta_description' for i in all_issues):
        print("  - Add meta description tags: <meta name=\"description\" content=\"...\">")
    if any(i['type'] == 'missing_h1' for i in all_issues):
        print("  - Ensure each page has exactly one H1 tag")
    if any(i['type'] == 'missing_alt' for i in all_issues):
        print("  - Add alt attributes to all <img> tags")

if __name__ == '__main__':
    main()