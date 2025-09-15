import os
import time
import feedparser
from crewai.tools import tool
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

@tool
def read_feed_tool(feed_url: str):
    """
    Use this when you need to read the content of an RSS feed.
    Returns a list of entries from the feed, each containing a title and a link.
    Input should be a 'feed_url' string. for example (http://feeds.arstechnica.com/arstechnica/index/)
    """
    feed = feedparser.parse(feed_url)
    entries = []
    for entry in feed.entries:
        entries.append({
            "title": entry.title,
            "link": entry.link
        })
    return entries

# @tool
# def search_tool(query: str):
#     """
#     Use this when you need to find information about current events or topics.
#     Returns a list of search results with titles, links, and snippets.
#     Input should be a 'query' string. for example (latest news on AI)
#     """
#     print(f"Searching for: {query}")
#     results = SerperDevTool.run(query)
#     return results


@tool
def scrape_tool(url: str):
    """
    Use this when you need to read the content of a website.
    Returns the content of a website, in case the website is not available, it returns 'No content'.
    Input should be a 'url' string. for example (https://www.bbc.com/news/....)
    """

    print(f"Scraping URL: {url}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)
        time.sleep(5)
        html = page.content()
        browser.close()
        soup = BeautifulSoup(html, "html.parser")

        unwanted_tags = [
            "header",
            "footer",
            "nav",
            "aside",
            "script",
            "style",
            "noscript",
            "iframe",
            "form",
            "button",
            "input",
            "select",
            "textarea",
            "img",
            "svg",
            "canvas",
            "audio",
            "video",
            "embed",
            "object",
        ]

        for tag in soup.find_all(unwanted_tags):
            tag.decompose()

        content = soup.get_text(separator=" ")

        return content if content != "" else "No content"
