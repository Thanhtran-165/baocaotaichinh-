#!/usr/bin/env python3
"""
Script to scrape HSX indices from https://www.hsx.vn/vi/cac-bo-chi-so/1
"""
import asyncio
import json
import csv
from datetime import datetime
from playwright.async_api import async_playwright

async def scrape_hsx_indices():
    """Scrape HSX indices data using Playwright"""
    print("Opening HSX indices page...")

    async with async_playwright() as p:
        # Launch browser
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        # Navigate to the HSX indices page
        url = "https://www.hsx.vn/vi/cac-bo-chi-so/1"
        await page.goto(url, wait_until="networkidle", timeout=60000)

        # Wait for content to load
        await asyncio.sleep(5)

        # Try to find and extract indices data
        # Take a screenshot to see what's on the page
        await page.screenshot(path="hsx_indices/screenshot.png", full_page=True)
        print("Screenshot saved to hsx_indices/screenshot.png")

        # Get page content
        content = await page.content()
        with open("hsx_indices/page_content.html", "w", encoding="utf-8") as f:
            f.write(content)
        print("Page content saved to hsx_indices/page_content.html")

        # Try to extract data from the page
        # Look for table or list elements containing index information
        try:
            # Check for common table selectors
            selectors = [
                "table",
                ".table",
                "[class*='table']",
                "[class*='index']",
                "[class*='chi-so']",
                "tbody tr",
                "[role='row']",
            ]

            indices_data = []
            for selector in selectors:
                elements = await page.query_selector_all(selector)
                if elements:
                    print(f"Found {len(elements)} elements with selector: {selector}")
                    for element in elements[:10]:  # Get first 10 elements
                        text = await element.inner_text()
                        if text and len(text.strip()) > 0:
                            indices_data.append({
                                'selector': selector,
                                'text': text.strip()
                            })
                    if indices_data:
                        break

            # Save extracted data
            if indices_data:
                with open("hsx_indices/extracted_data.json", "w", encoding="utf-8") as f:
                    json.dump(indices_data, f, ensure_ascii=False, indent=2)
                print(f"Extracted {len(indices_data)} data items")

            # Also check for API calls in network
            print("\nChecking for API requests...")
            # Look for data in script tags or JSON data
            scripts = await page.query_selector_all("script")
            for i, script in enumerate(scripts):
                text = await script.inner_text()
                if "index" in text.lower() or "chi_so" in text.lower() or "indices" in text.lower():
                    with open(f"hsx_indices/script_{i}.js", "w", encoding="utf-8") as f:
                        f.write(text[:5000])  # Save first 5000 chars
                    print(f"Saved script_{i}.js")

        except Exception as e:
            print(f"Error extracting data: {e}")

        await browser.close()

    print("\nDone! Check the hsx_indices folder for results.")

if __name__ == "__main__":
    asyncio.run(scrape_hsx_indices())
