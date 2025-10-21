import requests
import urllib.parse
import json

# Define your token globally or pass it into the function
token = "05a35087a7354f9aba3810157ba6ffb7cd1f2dad638"

def scrape_instagram_profile(username: str):
    """
    Scrapes an Instagram user's web profile info using the scrape.do API.

    Args:
        username (str): The Instagram username to look up.

    Returns:
        requests.Response: The response object from the request, or None on failure.
    """
    if not username:
        print("Error: Username is required.")
        return None

    api_token = token
    # This is the target URL we want scrape.do to fetch
    target_url = f"https://www.instagram.com/api/v1/users/web_profile_info/?username={username}&hl=en"

    # *** FIX 1: URL-encode the target URL ***
    # This is critical. Otherwise, the '?' and '&' in the target_url
    # will break the scrape_do_url.
    encoded_url = urllib.parse.quote(target_url)

    # This is the final URL for the scrape.do API
    scrape_do_url = f"http://api.scrape.do?token={api_token}&url={encoded_url}"

    # These are the headers you want scrape.do to use when IT requests the target_url
    headers = {
        "accept": "*/*",
        "accept-language": "en-US,en;q=0.7",
        "priority": "u=1, i",
        # *** FIX 2: Made the referer more realistic ***
        "referer": f"https://www.instagram.com/{username}/",
        "sec-ch-ua": "\"Brave\";v=\"141\", \"Not?A_Brand\";v=\"8\", \"Chromium\";v=\"141\"",
        "sec-ch-ua-full-version-list": "\"Brave\";v=\"141.0.0.0\", \"Not?A_Brand\";v=\"8.0.0.0\", \"Chromium\";v=\"141.0.0.0\"",
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-model": "\"\"",
        "sec-ch-ua-platform": "\"Windows\"",
        "sec-ch-ua-platform-version": "\"19.0.0\"",
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "sec-gpc": "1",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36",
        "x-asbd-id": "359341",
        "x-csrftoken": "dnwJv96IGRy7z9D8WLCeOa",
        "x-ig-app-id": "936619743392459",
        "x-ig-www-claim": "0",
        "x-requested-with": "XMLHttpRequest",
        "x-web-session-id": "7h7n55:c3l041:aounvb",
        "Cookie": "ig_did=EE86F86F-63F9-4500-B9CC-7264FB78A329; csrftoken=dnwJv96IGRy7z9D8WLCeOa; datr=niXyaBcVNb0G0QiqAi8R36rJ; ig_nrcb=1; dpr=1.125; mid=aPIloQALAAF5nfyG1pxHsVOivy2h; ps_l=1; ps_n=1; wd=972x836",
    }

    try:
        print(f"Sending request to: {scrape_do_url}")
        # Passing 'headers' here tells scrape.do to use them for its request
        response = requests.get(scrape_do_url, headers=headers)

        # Raise an exception for bad status codes (4xx or 5xx)
        response.raise_for_status()
        
        return response

    except requests.exceptions.RequestException as e:
        print(f"An error occurred: {e}")
        return None


def get_instagram_channel_info(data: dict):
    """
    Analyzes the provided Instagram JSON data and extracts channel and post information.
    (This function was correct, no changes needed)
    """
    channel_info = {}
    posts_info = []

    user_data = data.get('data', {}).get('user', {})

    if user_data:
        # --- Channel Information ---
        channel_info = {
            'username': user_data.get('username'),
            'full_name': user_data.get('full_name'),
            'biography': user_data.get('biography'),
            'followers': user_data.get('edge_followed_by', {}).get('count'),
            'following': user_data.get('edge_follow', {}).get('count'),
            'is_verified': user_data.get('is_verified'),
            'is_business_account': user_data.get('is_business_account'),
            'business_category_name': user_data.get('business_category_name'),
            'profile_pic_url': user_data.get('profile_pic_url_hd'),
            'external_url': user_data.get('external_url'),
            'bio_links': [link.get('url') for link in user_data.get('bio_links', [])]
        }

        # --- Posts Information ---
        timeline_media = user_data.get('edge_owner_to_timeline_media', {}).get('edges', [])
        for post in timeline_media:
            node = post.get('node', {})
            # Handle potential missing caption
            caption_edges = node.get('edge_media_to_caption', {}).get('edges', [])
            caption = ""
            if caption_edges:
                caption = caption_edges[0].get('node', {}).get('text', "")

            post_info = {
                'id': node.get('id'),
                'shortcode': node.get('shortcode'),
                'is_video': node.get('is_video'),
                'caption': caption,
                'likes': node.get('edge_liked_by', {}).get('count'),
                'comments': node.get('edge_media_to_comment', {}).get('count'),
                'display_url': node.get('display_url'),
                'taken_at_timestamp': node.get('taken_at_timestamp'),
                'video_view_count': node.get('video_view_count') if node.get('is_video') else None
            }
            posts_info.append(post_info)

    return [channel_info], posts_info


def get_channel_feeds(url: str):
    # Extract username from the full URL
    try:
        username = url.split("/")[-1]
        if not username:





            
             username = url.split("/")[-2] # Handle trailing slash
    except IndexError:
        print(f"Error: Could not parse username from URL: {url}")
        return None
    
    response = scrape_instagram_profile(username)

    # *** FIX 3: Improved error handling ***
    if response is None:
        print("Failed to scrape Instagram profile, response was None.")
        return None

    print("\n--- Raw Response Text ---")
    print(response.text)
    print("--------------------------\n")

    try:
        # Try to parse the JSON
        instagram_data = json.loads(response.text)
    except json.JSONDecodeError:
        print("Error: Failed to decode JSON from the response.")
        print("The scraping service may have been blocked or returned an error page.")
        return None

    # If JSON parsing is successful, process the data
    return get_instagram_channel_info(instagram_data)


if __name__ == "__main__":
    url = "https://www.instagram.com/superbiker14/"
    channel_data, posts_data = get_channel_feeds(url)
    
    if channel_data:
        print("--- Channel Info ---")
        print(json.dumps(channel_data, indent=2))
        
        print("\n--- Posts Info ---")
        print(json.dumps(posts_data, indent=2))