import requests
import re
import sys
import json
from urllib.parse import urlencode, quote
import time
token = "05a35087a7354f9aba3810157ba6ffb7cd1f2dad638"
def get_tiktok_data(profile_url: str):
    """
    Fetches TikTok channel and post info using the scrape.do proxy.
    
    This works in two steps:
    1. Scrape the profile page HTML to find the user's secUid.
    2. Use that secUid to call TikTok's internal API for post data.
    """
    
    # Your scrape.do API token
    API_TOKEN = token

    # -----------------------------------------------------------------
    # STEP 1: Scrape the profile page to find the secUid
    # -----------------------------------------------------------------
    #print(f"[INFO] Step 1: Fetching profile page to find secUid: {profile_url}")
    
    try:
        # Build the scrape.do URL for the profile page
        scrape_do_profile_url = f"http://api.scrape.do?token={API_TOKEN}&url={quote(profile_url)}"
        
        response = requests.get(scrape_do_profile_url)
        response.raise_for_status() # Raise an error for bad responses (4xx or 5xx)
        
        html_content = response.text
        
        # Use regex to find the secUid in the page's HTML/JSON data
        # This is the most fragile part and may break if TikTok changes their site
        match = re.search(r'"secUid":"(.*?)"', html_content)
        aid = 1988
        if not match:
            #print("[ERROR] Could not find secUid on the profile page. The site structure may have changed.")
            return None
            
        secUid = match.group(1)

        #print(f"[SUCCESS] Step 1: Found secUid: {secUid}")

    except requests.RequestException as e:
        #print(f"[ERROR] Step 1: Failed to fetch profile page: {e}")
        return None
    # secUid = "MS4wLjABAAAArREIpxVDUxcCb_z17qYtmcVzhiWFQFNFkUrHCXjE2LskUSbeIgGqjoas0nPViJYD"
    # -----------------------------------------------------------------
    # STEP 2: Call the posts API using the found secUid
    # -----------------------------------------------------------------
    #print("[INFO] Step 2: Fetching posts from TikTok's API...")
    
    try:
        # This is the internal API endpoint for fetching a user's posts
        # We use the secUid we just found
        tiktok_api_url = f"https://www.tiktok.com/api/post/item_list/?aid={aid}&count=30&secUid={secUid}&cursor=0"
        
        # Build the scrape.do URL for the API call
        scrape_do_api_url = f"http://api.scrape.do?token={API_TOKEN}&url={quote(tiktok_api_url)}"
        
        api_response = requests.get(scrape_do_api_url)
        #print(api_response.text)
        api_response.raise_for_status()
        
        # The API returns JSON directly
        data = api_response.json()
        #print("[SUCCESS] Step 2: Successfully fetched API data.")
        return data

    except requests.RequestException as e:
        #print(f"[ERROR] Step 2: Failed to fetch API data: {e}")
        return None
    except json.JSONDecodeError:
        #print("[ERROR] Step 2: Failed to decode JSON from API response. The proxy may have been blocked.")
        #print("Response text:", api_response.text[:200] + "...") # #print first 200 chars
        return None

# --- --- --- --- ---
# HOW TO RUN
# --- --- --- --- ---
def get_channel_feeds(tiktok_profile_url: str):

    
    
    # tiktok_profile_url = "https://www.tiktok.com/@ishowspeed" # Default example
        
    max_retries = 5
    
    for i in range(max_retries):
    
        tiktok_data = get_tiktok_data(tiktok_profile_url)
        if tiktok_data:
            break
        else:
            print(f"[error] {i+1} of {max_retries}: No TikTok data found")
            time.sleep(1)
    if not tiktok_data:
        raise Exception(f"No TikTok data found , verify the profile url {tiktok_profile_url}\n and verify the aid if changed or not changed ")

    
    
    if tiktok_data:
        #print("\n--- API Response (Partial) ---")
        posts = []
        channel = {}
        channel['id'] = tiktok_data['itemList'][0].get('author', {}).get('uniqueId')
        channel['name'] = tiktok_data['itemList'][0].get('author', {}).get('nickname')
        channel['image'] = tiktok_data['itemList'][0].get('author', {}).get('avatarLarger')
        channel['bio'] = tiktok_data['itemList'][0].get('author', {}).get('signature')
        channel['verified'] = tiktok_data['itemList'][0].get('author', {}).get('verified')
        
        # stats
        channel['stats'] = tiktok_data['itemList'][0].get('authorStats', {})
        # The response is large, so let's just #print the post list
        if "itemList" in tiktok_data:
            #print(f"Found {len(tiktok_data['itemList'])} posts.")
            
            # #print info about the first post
            for post_line in tiktok_data['itemList']:
                post = {}
                post['id'] = post_line.get('id')
                post['desc'] = post_line.get('desc')
                post['createTime'] = post_line.get('createTime')
                post['stats'] = post_line.get('stats')
                post['stats'] = post_line.get('stats', {}).get('diggCount')
                post['comments'] = post_line.get('stats', {}).get('commentCount')
                post['shares'] = post_line.get('stats', {}).get('shareCount')
                posts.append(post)
            
                
            # # You can save the full response to a file
            # with open("tiktok_posts.json", "w", encoding="utf-8") as f:
            #     json.dump(posts, f, indent=4, ensure_ascii=False)
            # #print("\n[INFO] Full data saved to tiktok_data.json")
        results = {
            "channel": channel,
            "posts": posts
        }
        
        return results
        
if __name__ == "__main__":
    tiktok_profile_url = "https://www.tiktok.com/@saad__hm00"
    results = get_channel_feeds(tiktok_profile_url)
    json.dump(results, open(f"tiktok_{tiktok_profile_url.split('/@')[-1]}.json", "w", encoding="utf-8"), indent=4, ensure_ascii=False)







