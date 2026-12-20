# Social Media Scraping Libraries

This repository contains Python libraries for scraping social media channel details and posts from **TikTok**, **Instagram**, and **YouTube**. Each library provides a simple `get_channel_feeds(url)` function that returns structured JSON data containing channel information and posts.

## Features

- **TikTok**: Scrape channel info and posts from TikTok profiles
- **Instagram**: Extract Instagram profile data and recent posts
- **YouTube**: Get YouTube channel details and video information
- **Unified API**: All libraries use the same `get_channel_feeds(url)` function signature
- **JSON Output**: Consistent JSON format across all platforms

## Installation

### Prerequisites

```bash
pip install requests beautifulsoup4
```

### API Tokens Required

These libraries use the [scrape.do](https://scrape.do) service for web scraping. You'll need to:

1. Sign up for a scrape.do account
2. Get your API token
3. Configure a private token for the modules you intend to use.

## Usage

### TikTok Scraping

```python
from tiktok import get_channel_feeds

# Scrape a TikTok profile
url = "https://www.tiktok.com/@username"
data = get_channel_feeds(url)

print(data)
```

**Output Structure:**
```json
{
    "channel": {
        "id": "username",
        "name": "Display Name",
        "image": "profile_image_url",
        "bio": "bio_text",
        "verified": true/false,
        "stats": {
            "followerCount": 12345,
            "followingCount": 123,
            "videoCount": 456,
            "heartCount": 789012
        }
    },
    "posts": [
        {
            "id": "post_id",
            "desc": "post_description",
            "createTime": 1234567890,
            "stats": 1234,
            "comments": 56,
            "shares": 78
        }
    ]
}
```

### Instagram Scraping

```python
from instagram import get_channel_feeds

# Scrape an Instagram profile
url = "username"  # Just the username, not the full URL
data = get_channel_feeds(url)

print(data)
```

**Output Structure:**
```json
{
    "channel_info": [
        {
            "username": "username",
            "full_name": "Full Name",
            "biography": "bio_text",
            "followers": 12345,
            "following": 123,
            "is_verified": true,
            "is_business_account": false,
            "business_category_name": null,
            "profile_pic_url": "profile_image_url",
            "external_url": "website_url",
            "bio_links": ["link1", "link2"]
        }
    ],
    "posts_info": [
        {
            "id": "post_id",
            "shortcode": "shortcode",
            "is_video": false,
            "caption": "post_caption",
            "likes": 1234,
            "comments": 56,
            "display_url": "image_url",
            "taken_at_timestamp": 1234567890,
            "video_view_count": null
        }
    ]
}
```

### YouTube Scraping

```python
from youtube import get_channel_feeds

# Scrape a YouTube channel
url = "https://www.youtube.com/@channelname/videos"
data = get_channel_feeds(url)

print(data)
```

**Output Structure:**
```json
{
    "channel_details": {
        "name": "Channel Name",
        "url": "https://www.youtube.com/channel/...",
        "subscribers": "123K subscribers",
        "video_count": "456 videos"
    },
    "video_details": [
        {
            "title": "Video Title",
            "url": "https://www.youtube.com/watch?v=...",
            "views": "1,234 views",
            "publish_date": "2 weeks ago",
            "thumbnail": "thumbnail_url"
        }
    ]
}
```

## Configuration

### Local credentials and sample data

The modules currently contain inline token assignments. Replace those assignments locally with a lookup such as `os.environ["SCRAPEDO_TOKEN"]` after importing `os`. Set the variable outside Git. Revoke any token previously committed.

To compare output shapes without live calls, inspect the top-level keys in [the Instagram example](instagram_channel_and_posts.json), [the TikTok example](tiktok_data.json), and [the YouTube example](channel_and_video_details.json). Redact personal identifiers before sharing samples.

### Error Handling

All libraries include retry logic and error handling:

- **TikTok**: 5 retry attempts with 1-second delays
- **Instagram**: Basic error handling with None returns
- **YouTube**: Graceful error handling with traceback logging

## Examples

### Complete Example

```python
# TikTok Example
from tiktok import get_channel_feeds as get_tiktok_feeds
from instagram import get_channel_feeds as get_instagram_feeds
from youtube import get_channel_feeds as get_youtube_feeds

# Scrape different platforms
tiktok_data = get_tiktok_feeds("https://www.tiktok.com/@username")
instagram_data = get_instagram_feeds("username")
youtube_data = get_youtube_feeds("https://www.youtube.com/@channelname/videos")

# Process the data
if tiktok_data:
    print(f"TikTok: {tiktok_data['channel']['name']} - {len(tiktok_data['posts'])} posts")

if instagram_data:
    print(f"Instagram: {instagram_data['channel_info'][0]['full_name']} - {len(instagram_data['posts_info'])} posts")

if youtube_data:
    print(f"YouTube: {youtube_data['channel_details']['name']} - {len(youtube_data['video_details'])} videos")
```

## File Structure

```
scrap-channel-and-posts-details/
├── tiktok.py              # TikTok scraping library
├── instagram.py           # Instagram scraping library
├── youtube.py             # YouTube scraping library
├── channel_and_video_details.json    # Sample YouTube output
├── instagram_channel_and_posts.json  # Sample Instagram output
└── tiktok_*.json          # Sample TikTok outputs
```

## Notes

- **Rate Limiting**: The libraries use scrape.do which has rate limits. Consider adding delays between requests for large-scale scraping.
- **Token Security**: Keep your API tokens secure and don't commit them to version control.
- **URL Formats**: 
  - TikTok: Full profile URL (`https://www.tiktok.com/@username`)
  - Instagram: Just username (`username`)
  - YouTube: Channel videos URL (`https://www.youtube.com/@channelname/videos`)
- **Data Freshness**: Data is scraped in real-time, so results may vary based on the current state of the profiles.

## Troubleshooting

1. **No data returned**: Check if the URL format is correct and the profile exists
2. **API errors**: Verify your scrape.do token is valid and has sufficient credits
3. **Parsing errors**: The libraries may need updates if the social media platforms change their structure

## License

This project is for educational purposes. Please respect the terms of service of the platforms you're scraping and use responsibly.

---

**Topics** · [python](https://github.com/topics/python) · [social-media](https://github.com/topics/social-media) · [data-extraction](https://github.com/topics/data-extraction) · [youtube](https://github.com/topics/youtube) · [instagram](https://github.com/topics/instagram) · [tiktok](https://github.com/topics/tiktok)
